# IDE Server Integration Guide

This server provides the backend orchestration for the Airtest IDE.

## Key Features
1. **Terminal Command API**: `POST /api/terminal`
   - Executes shell commands and returns stdout/stderr.
2. **Device Discovery API**: `GET /api/devices`
   - Parses `adb devices` to return a list of connected device IDs and their status.
3. **Socket.io Integration**: Real-time events for test status updates.

## Performance Note: Screen Streaming (H.264)
As specified, real-time screen streaming via H.264 is technically complex to implement correctly in Node.js from scratch (risk of RAM spikes/memory leaks). 

**Recommended Solution**: Use **[ws-scrcpy](https://github.com/NetEase/ws-scrcpy)**.
- **Why?** It handles the binary stream conversion from device to the browser via WebSockets efficiently.
- **How to integrate?**
  1. Set up a sidecar `ws-scrcpy` server (Node.js).
  2. In your React IDE (Client), embed the `ws-scrcpy` frontend component into a `<div>` or an `<iframe>`.
  3. This server (`index.js`) can then focus on control logic (test execution, device management) while `ws-scrcpy` handles the heavy lifting of the video stream.

## Setup
```bash
cd ide/server
npm install
npm start
```
