import "@/css/theme.css";
import "@/css/app.css";

import { startApplication } from "djangospice";

import { LibrariesInitializer } from "./core/libraries.js";
import { AlpineInitializer } from "./core/alpine.js";
import { HtmxInitializer } from "./core/htmx.js";
import { SocketInitializer } from "./core/socket.js";
import { JobsInitializer } from "./core/jobs.js";
import { NotificationsInitializer } from "./core/notifications.js";

startApplication({
    application: {
        name: "Djangospice",
        root: document,
        autoMount: true,
    },

    configure(app) {
        app.initializers.register("libraries", LibrariesInitializer);
        app.initializers.register("alpine", AlpineInitializer);
        app.initializers.register("htmx", HtmxInitializer);
        app.initializers.register("socket", SocketInitializer);
        app.initializers.register("jobs", JobsInitializer);
        app.initializers.register("notifications", NotificationsInitializer);
    },
})
.then((app) => {
    globalThis.djangospice = app;
})
.catch((error) => {
    console.error("Djangospice application failed to start:", error);
});
