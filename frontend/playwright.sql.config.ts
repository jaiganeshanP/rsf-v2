import {defineConfig} from "@playwright/test";
export default defineConfig({testDir:"./e2e",testMatch:"**/*.sql-demo.ts",workers:1,timeout:120_000,expect:{timeout:15000},use:{baseURL:process.env.RSF_SQL_BASE_URL??"http://127.0.0.1:3024",channel:"chrome",headless:true}});
