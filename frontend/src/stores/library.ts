import { defineStore } from "pinia";
import { api } from "../api";
import type { Entry } from "../types";
export const useLibrary = defineStore("library", {
  state: () => ({ items: [] as Entry[], current: null as Entry | null }),
  actions: {
    async load() {
      this.items = await api<Entry[]>("graphs");
    },
    select(entry: Entry) {
      this.current = structuredClone(JSON.parse(JSON.stringify(entry)));
    },
    accept(entry: Entry) {
      this.items = [entry, ...this.items.filter((i) => i.id !== entry.id)];
      this.select(entry);
    },
    async save() {
      if (this.current)
        this.accept(
          await api<Entry>("graphs/" + this.current.id, "PUT", this.current),
        );
    },
  },
});
