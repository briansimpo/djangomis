import { Table } from "./Table.js";

const app = globalThis.djangospice;

app.components.register("table", new Table());

