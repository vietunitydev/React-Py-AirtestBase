const http = require('http');
const { Server } = require('socket.io');
const app = require('./src/app');
const config = require('./src/config');
const socketHandler = require('./src/sockets');

const server = http.createServer(app);
const io = new Server(server, {
    cors: {
        origin: config.CORS_ORIGIN,
        methods: ["GET", "POST"]
    }
});

// Initialize Sockets
socketHandler(io);

server.listen(config.PORT, () => {
    console.log(`IDE Server running on http://localhost:${config.PORT}`);
    console.log('Note: To stream H.264 video, integrate ws-scrcpy as suggested.');
});
