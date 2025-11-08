from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse
import playwright
from playwright.async_api import async_playwright
from datetime import datetime, timezone
import time
import json

app = FastAPI(title="Flight Search API")

async def scrape_flights(origin: str, destination: str, journey_date: str = None):
    """
    Scrape flight data using Playwright automation
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        try:
            await page.goto("https://www.budgetticket.in", wait_until="domcontentloaded", timeout=60000)
        except Exception:
            try:
                await page.goto("https://www.budgetticket.in", wait_until="load", timeout=60000)
            except Exception:
                await page.goto("https://www.budgetticket.in", timeout=0)

        # Track searched cities and stamp time
        search_datetime = datetime.now(timezone.utc).isoformat()

        # Origin
        await page.wait_for_selector("input[placeholder='Select Origin City']", timeout=10000)
        origin_el = await page.query_selector("input[placeholder='Select Origin City']")
        await origin_el.click()
        await origin_el.hover()
        await origin_el.type(origin, delay=100)
        await page.wait_for_timeout(3000)
        await page.keyboard.press("Enter")

        # Destination
        await page.keyboard.press("Tab")
        await page.wait_for_selector("input:focus", timeout=5000)
        dest_el = await page.query_selector("input:focus")
        await dest_el.type(destination, delay=100)
        await page.wait_for_timeout(3000)
        await page.keyboard.press("Enter")
        await page.wait_for_load_state("load")

        # Submit search
        await page.wait_for_selector("input[type='submit']", timeout=10000)
        submit_btn = await page.query_selector("input[type='submit']")
        await submit_btn.click()
        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_timeout(10000)
        await page.wait_for_selector("[id^='Flight_']")

        cards = await page.query_selector_all("[id^='Flight_']")
        results = []

        for element in cards:
            try:
                airline_details = list((await element.query_selector("div.d-flex.justify-content-start")).inner_text().strip().split("\n"))
                airline_name = airline_details[0]
                flight_number = airline_details[-1]

                departure_details = list((await element.query_selector("div.col-4.col-md-3.text-right.p-0")).inner_text().strip().split("\n"))
                departure_time = departure_details[1]
                
                arrival_details = list((await element.query_selector("div.col-4.col-md-3.text-left.p-0")).inner_text().strip().split("\n"))
                arrival_time = arrival_details[1]

                price_element = await element.query_selector("p.text-gray.roboto_font.mb-0.text-primary.ng-binding.ng-scope.h4")
                price = await price_element.inner_text() if price_element else "N/A"
                price = price.strip()

                results.append({
                    "airline": airline_name,
                    "flight_number": flight_number,
                    "departure": departure_time,
                    "arrival": arrival_time,
                    "price": price,
                    "origin": origin,
                    "destination": destination,
                    "searchdatetime": search_datetime
                })

            except Exception as e:
                print(f"Skipping card due to error: {str(e)}")
                continue

        await browser.close()
        print(len(results))
        return results

@app.get("/flight-search")
async def search_flights(
    origin: str = Query(..., description="Origin city (e.g., Bangalore)"),
    destination: str = Query(..., description="Destination city (e.g., Delhi)"),
    journey_date: str = Query(None, description="Journey date (YYYY-MM-DD format, optional)")
):
    """
    Search for flights between origin and destination
    """
    try:
        flights = await scrape_flights(origin, destination, journey_date)
        return JSONResponse(content=flights)
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"error": f"Failed to scrape flights: {str(e)}"}
        )

@app.get("/")
async def root():
    return {"message": "Flight Search API - Use /flight-search endpoint"}
