package com.pickpredict.auth.service;

import com.pickpredict.auth.config.JwtProperties;
import io.jsonwebtoken.Claims;
import io.jsonwebtoken.JwtException;
import io.jsonwebtoken.Jwts;
import io.jsonwebtoken.security.Keys;
import org.springframework.stereotype.Service;

import javax.crypto.SecretKey;
import java.nio.charset.StandardCharsets;
import java.util.Date;
import java.util.UUID;

@Service
public class JwtService {

    private final JwtProperties props;
    private final SecretKey signingKey;

    public JwtService(JwtProperties props) {
        this.props = props;
        this.signingKey = Keys.hmacShaKeyFor(props.getSecret().getBytes(StandardCharsets.UTF_8));
    }

    /** Generate a signed HS256 access token with sub = userId UUID string. */
    public String generateAccessToken(UUID userId) {
        long now = System.currentTimeMillis();
        return Jwts.builder()
                .subject(userId.toString())
                .issuedAt(new Date(now))
                .expiration(new Date(now + props.getExpiryMs()))
                .signWith(signingKey)
                .compact();
    }

    /** Generate a random UUID refresh token (stored BCrypt-hashed in DB). */
    public String generateRefreshToken() {
        return UUID.randomUUID().toString();
    }

    /**
     * Extract userId from a valid access token.
     * @throws JwtException if the token is invalid or expired.
     */
    public UUID extractUserId(String token) {
        Claims claims = Jwts.parser()
                .verifyWith(signingKey)
                .build()
                .parseSignedClaims(token)
                .getPayload();
        return UUID.fromString(claims.getSubject());
    }

    /** Returns true if the token signature is valid and not expired. */
    public boolean isValid(String token) {
        try {
            extractUserId(token);
            return true;
        } catch (JwtException | IllegalArgumentException e) {
            return false;
        }
    }

    public long getExpirySeconds() {
        return props.getExpiryMs() / 1000;
    }
}
