# AudioMeta Update Server

Backend update system for **AudioMeta**, developed by **SoniCore**.

This server is responsible for handling update checks, version verification, and update information delivery for the AudioMeta mobile application.

---

## Overview

The **AudioMeta Update Server** is a lightweight backend service used by the AudioMeta app to determine whether a newer version of the application is available.

It ensures users receive the latest features, improvements, and security updates while maintaining a fast and reliable update-checking process.

---

## Features

- Version verification system
- Secure update checking
- Lightweight API responses
- Fast and reliable infrastructure
- Optimized for mobile applications

---

## How It Works

1. The **AudioMeta mobile app** sends a request to the update server.
2. The server checks the current version against the latest available version.
3. The server returns update information to the app.
4. If a newer version exists, the app prompts the user to update.

---

## Example API Response

```json
{
 "version_name": "1.0.0",
 "version_code": 1,
 "force_update": false
}

```

---

## Server Status

The update server is designed to be:

- Reliable
- Lightweight
- Highly available

Status: **Online**

---

## Usage

This is an **internal backend service** used exclusively by the AudioMeta application.  
It does not provide a public web interface.

To use AudioMeta, download the official app from the Google Play Store.

---

## AudioMeta

**AudioMeta** is an advanced audio metadata editing application that allows users to manage and edit metadata of their audio files easily.

Features include:

- Edit title, artist, album, genre
- Modify embedded metadata tags
- Organize audio libraries
- Fast and simple metadata editing tools

---

## Developer

Developed by **SoniCore**

© 2026 SoniCore. All rights reserved.