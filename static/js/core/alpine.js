
import Alpine from "alpinejs";

export const AlpineInitializer = {
    initialize() {
        if (Alpine._started) return;

        Alpine.start();
    },
};
