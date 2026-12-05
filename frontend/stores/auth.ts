import { defineStore } from "pinia";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    access: "" as string,
    refresh: "" as string,
    loaded: false,
  }),
  getters: {
    isAuthenticated: (s) => Boolean(s.access),
  },
  actions: {
    load() {
      if (this.loaded) return;
      if (import.meta.client) {
        this.access = localStorage.getItem("pharmacy_access") || "";
        this.refresh = localStorage.getItem("pharmacy_refresh") || "";
      }
      this.loaded = true;
    },
    setTokens(access: string, refresh: string) {
      this.access = access;
      this.refresh = refresh;
      if (import.meta.client) {
        localStorage.setItem("pharmacy_access", access);
        localStorage.setItem("pharmacy_refresh", refresh);
      }
    },
    clear() {
      this.access = "";
      this.refresh = "";
      if (import.meta.client) {
        localStorage.removeItem("pharmacy_access");
        localStorage.removeItem("pharmacy_refresh");
      }
    },
  },
});
