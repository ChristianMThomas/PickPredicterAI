package com.pickpredict.auth.dto;

public record TokenResponse(
    String accessToken,
    String refreshToken,
    long expiresIn   // seconds until access token expires
) {}
