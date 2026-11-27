import {expect,test} from "@playwright/test";

test("Market datasets show verified evidence or an honest empty state",async({page})=>{
 await page.goto("/login");await page.getByLabel("Email address").fill("emp.finedge@rsf.local");await page.getByLabel("Password",{exact:true}).fill("demo-password-123");await page.getByRole("button",{name:"Sign in",exact:true}).click();await expect(page).toHaveURL(/\/assessments$/);
 await page.goto("/market-data");await expect(page.getByRole("heading",{name:"Market Job-Posting Datasets",exact:true})).toBeVisible();
 const response=await page.request.get("/api/v1/market-datasets/summary");expect(response.ok()).toBeTruthy();const summary=await response.json();
 await expect(page.getByText("Total unique postings",{exact:true})).toBeVisible();
 if(summary.total_unique_postings===0){await expect(page.getByText(/No job-posting records collected yet/)).toBeVisible();await expect(page.getByText("Insufficient data",{exact:true}).first()).toBeVisible();await expect(page.getByRole("heading",{name:"Market Demand & Role Intelligence Map",exact:true})).toHaveCount(0);}
 else {await expect(page.getByRole("heading",{name:"Market Demand & Role Intelligence Map",exact:true})).toBeVisible();}
 await expect(page.getByRole("button",{name:/Ingest Dataset/})).toHaveCount(0);
});
