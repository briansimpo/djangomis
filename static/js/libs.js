import htmx from "htmx.org";
import Alpine from "alpinejs";


export const Libraries = {
    
    initialize(app) {
        globalThis.htmx = htmx;
        globalThis.Alpine = Alpine;

        app.libraries = {
            htmx,
            Alpine,
        };

        this.configureAlpine(app);
        this.configureHTMX(app);
    },

    configureAlpine(app) {
        const Alpine = app.libraries?.Alpine;

        if (!Alpine) {
            throw new Error("Alpine.js has not been registered.");
        }

        if (Alpine._started) return;

        Alpine.start();
    },

    configureHTMX(app) {
        const htmx = app.libraries?.htmx;

        if (!htmx) {
            throw new Error("HTMX has not been registered.");
        }

        const handler = (event) => {
            const csrfToken = document
                .querySelector('meta[name="csrf-token"]')
                ?.getAttribute("content");

            if (csrfToken) {
                event.detail.headers["X-CSRFToken"] = csrfToken;
            }
        };

        document.addEventListener(
            "htmx:configRequest",
            handler
        );
    },
};

