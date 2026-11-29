import "@fortawesome/fontawesome-free/js/all";
import htmx from "htmx.org";
import Alpine from "alpinejs";
import Sortable from "sortablejs";

export const LibrariesInitializer = {
    initialize(app) {
        globalThis.htmx = htmx;
        globalThis.Alpine = Alpine;
        globalThis.Sortable = Sortable;

        app.libraries = {
            htmx,
            Alpine,
            Sortable,
        };
    },
};
