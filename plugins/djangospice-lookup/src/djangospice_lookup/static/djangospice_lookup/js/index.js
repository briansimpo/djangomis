import {Lookup} from "./Lookup.js"


const app = globalThis.djangospice;

app.components.register("lookup", new Lookup());

