
export const JobsInitializer = {
    initialize(app) {
        const body = document.body;

        const events = [
            "job_queued",
            "job_started",
            "job_progressed",
            "job_retrying",
            "job_completed",
            "job_failed",
        ];

        for (const event of events) {
            app.events.on(event, (data) => {
                globalThis.htmx?.trigger(body, "refresh-jobs", data);
            });
        }
    },
};
