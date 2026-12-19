import { bindings, defineConfig, triggers } from "cf/config";

export default defineConfig({
	worker: {
		name: "mac-weekly-site",
		compatibilityDate: "2026-12-01",
		entrypoint: "../worker.mjs",
		assets: {
			runWorkerFirst: true,
		},
		triggers: [
			triggers.fetch({ pattern: "woodui.com/weekly*", zone: "woodui.com" }),
			triggers.fetch({ pattern: "www.woodui.com/weekly*", zone: "woodui.com" }),
		],
		env: {
			ASSETS: bindings.assets(),
		},
	},
});
