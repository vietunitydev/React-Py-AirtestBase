const terminalSocket = (io) => {
    io.on('connection', (socket) => {
        console.log('Client connected:', socket.id);

        socket.on('run-test', (data) => {
            console.log('Socket request to run test:', data);
            socket.emit('test-status', { status: 'started', timestamp: new Date() });
        });

        socket.on('disconnect', () => {
            console.log('Client disconnected:', socket.id);
        });
    });
};

module.exports = terminalSocket;
