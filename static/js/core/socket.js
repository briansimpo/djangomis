
export const SocketInitializer = {
    initialize(app) {
        const socket = app.services.get("socket");

        if (!socket) {
            console.warn("Socket service is unavailable.");
            return;
        }

        const events = {
            connected: () => console.log("Socket connected"),
            disconnected: () => console.log("Socket disconnected"),
            reconnect_failed: event =>
                console.error("Socket reconnection failed:", event),
            error: event => console.error("Socket error:", event),
        };

        for (const [event, callback] of Object.entries(events)) {
            socket.on(event, callback);
        }

        if (socket.status === "connected") {
            console.log("Socket connected");
        }
    },
};
