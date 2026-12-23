import { defineConfig } from 'cf/config'

export default defineConfig({
  worker: {
    name: 'countryhistory',
    compatibilityDate: '2026-12-22',
    domains: ['countryhistory.org'],
    workersDev: false,
    previewUrls: false,
  },
})
