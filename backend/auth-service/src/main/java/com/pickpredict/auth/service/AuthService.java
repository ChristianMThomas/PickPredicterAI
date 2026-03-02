package com.pickpredict.auth.service;

import com.pickpredict.auth.dto.LoginRequest;
import com.pickpredict.auth.dto.RegisterRequest;
import com.pickpredict.auth.dto.TokenResponse;
import com.pickpredict.auth.model.RefreshToken;
import com.pickpredict.auth.model.User;
import com.pickpredict.auth.repository.RefreshTokenRepository;
import com.pickpredict.auth.repository.UserRepository;
import org.springframework.http.HttpStatus;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

import java.time.OffsetDateTime;

@Service
@Transactional
public class AuthService {

    private final UserRepository userRepo;
    private final RefreshTokenRepository refreshRepo;
    private final JwtService jwtService;
    private final PasswordEncoder passwordEncoder;

    public AuthService(UserRepository userRepo,
                       RefreshTokenRepository refreshRepo,
                       JwtService jwtService,
                       PasswordEncoder passwordEncoder) {
        this.userRepo = userRepo;
        this.refreshRepo = refreshRepo;
        this.jwtService = jwtService;
        this.passwordEncoder = passwordEncoder;
    }

    public TokenResponse register(RegisterRequest req) {
        if (userRepo.existsByEmail(req.email())) {
            throw new ResponseStatusException(HttpStatus.CONFLICT, "Email already registered");
        }

        User user = new User();
        user.setEmail(req.email());
        user.setPasswordHash(passwordEncoder.encode(req.password()));
        userRepo.save(user);

        return buildTokenResponse(user);
    }

    public TokenResponse login(LoginRequest req) {
        User user = userRepo.findByEmail(req.email())
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid credentials"));

        if (!passwordEncoder.matches(req.password(), user.getPasswordHash())) {
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid credentials");
        }

        return buildTokenResponse(user);
    }

    public TokenResponse refresh(String rawRefreshToken) {
        String hash = passwordEncoder.encode(rawRefreshToken);

        // Find by iterating — BCrypt encode is non-deterministic so we must search differently.
        // Since token_hash is unique we store the token itself hashed; to look it up we need
        // to compare with matches(). Fetch candidate tokens by user is impractical here, so
        // we store the hash using a deterministic approach: SHA-256 hex instead of BCrypt.
        // NOTE: implementation uses SHA-256 hex for token_hash lookup (see buildTokenResponse).
        RefreshToken stored = refreshRepo.findByTokenHash(sha256Hex(rawRefreshToken))
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Invalid refresh token"));

        if (stored.getExpiresAt().isBefore(OffsetDateTime.now())) {
            refreshRepo.delete(stored);
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED, "Refresh token expired");
        }

        User user = stored.getUser();
        // Rotate: delete old, issue new
        refreshRepo.delete(stored);

        return buildTokenResponse(user);
    }

    public void logout(String rawRefreshToken) {
        refreshRepo.findByTokenHash(sha256Hex(rawRefreshToken))
                .ifPresent(refreshRepo::delete);
    }

    /** Purge expired refresh tokens daily to prevent unbounded table growth. */
    @Scheduled(fixedDelay = 86_400_000)
    public void purgeExpiredTokens() {
        refreshRepo.deleteExpired(OffsetDateTime.now());
    }

    // ----------------------------------------------------------------

    private TokenResponse buildTokenResponse(User user) {
        String rawRefresh = jwtService.generateRefreshToken();

        RefreshToken refreshToken = new RefreshToken();
        refreshToken.setUser(user);
        refreshToken.setTokenHash(sha256Hex(rawRefresh));
        refreshToken.setExpiresAt(OffsetDateTime.now().plusDays(30));
        refreshRepo.save(refreshToken);

        String accessToken = jwtService.generateAccessToken(user.getId());

        return new TokenResponse(accessToken, rawRefresh, jwtService.getExpirySeconds());
    }

    /** SHA-256 hex digest — deterministic, suitable for token_hash lookup. */
    private static String sha256Hex(String input) {
        try {
            java.security.MessageDigest md = java.security.MessageDigest.getInstance("SHA-256");
            byte[] digest = md.digest(input.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(digest.length * 2);
            for (byte b : digest) sb.append(String.format("%02x", b));
            return sb.toString();
        } catch (java.security.NoSuchAlgorithmException e) {
            throw new RuntimeException("SHA-256 not available", e);
        }
    }
}
