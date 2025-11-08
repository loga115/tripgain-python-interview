import playwright
from playwright.sync_api import sync_playwright
from datetime import date, timedelta, datetime, timezone
import time
import re, json
def run():
    with sync_playwright() as p: 
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        try:
            # Some sites never reach "networkidle" because of persistent analytics/ads; use DOMContentLoaded with a higher timeout.
            page.goto("https://www.budgetticket.in", wait_until="domcontentloaded", timeout=60000)
        except Exception:
            # Fallback: try a load wait; if that still times out, perform a navigation without waiting to avoid a hard crash.
            try:
                page.goto("https://www.budgetticket.in", wait_until="load", timeout=60000)
            except Exception:
                page.goto("https://www.budgetticket.in", timeout=0)

        # Track searched cities and stamp time
        search_origin = "BLR"
        search_destination = "DEL"
        search_datetime = datetime.now(timezone.utc).isoformat()

        # Origin
        page.wait_for_selector("input[placeholder='Select Origin City']", timeout=10000)
        origin_el = page.query_selector("input[placeholder='Select Origin City']")
        # Focus the origin input, hover to reveal suggestions, and type slowly to trigger autocomplete
        origin_el.click()
        origin_el.hover()
        origin_el.type(search_origin, delay=100)
        page.wait_for_timeout(3000)
        page.keyboard.press("Enter")

        # Destination
        # Move focus to destination by tabbing and grab the focused input element
        page.keyboard.press("Tab")
        page.wait_for_selector("input:focus", timeout=5000)
        dest_el = page.query_selector("input:focus")
        dest_el.type(search_destination, delay=100)
        page.wait_for_timeout(3000)
        page.keyboard.press("Enter")
        # Wait until results are fully loaded: avoid "networkidle" which may never occur; wait for full load instead.
        page.wait_for_load_state("load")
        # Journey date: pick a valid future date (7 days from today) and try to set it into a date input (cant automate cal)

        # Submit search
        page.wait_for_selector("input[type='submit']", timeout=10000)
        page.query_selector("input[type='submit']").click()
        page.wait_for_load_state("domcontentloaded")
        page.wait_for_timeout(10000)
        page.wait_for_selector("[id^='Flight_']")

        cards = page.query_selector_all("[id^='Flight_']")
        results = []
        num = len(cards)

        for element in cards:
            try:
                airline_details = list(element.query_selector("div.d-flex.justify-content-start").inner_text().strip().split("\n"))
                airline_name = airline_details[0]
                flight_number = airline_details[-1]

                departure_details = list(element.query_selector("div.col-4.col-md-3.text-right.p-0").inner_text().strip().split("\n"))
                departure_time = departure_details[1]
                
                arrival_details = list(element.query_selector("div.col-4.col-md-3.text-left.p-0").inner_text().strip().split("\n"))
                arrival_time = arrival_details[1]

                price = element.query_selector("p.text-gray.roboto_font.mb-0.text-primary.ng-binding.ng-scope.h4").inner_text().strip()

                results.append({
                    "airline_name": airline_name,
                    "flight_number": flight_number,
                    "departure_time": departure_time,
                    "arrival_time": arrival_time,
                    "price": price,
                    "searchdatetime": datetime.now().isoformat(),
                    "origin": search_origin,
                    "destination": search_destination
                })

            except Exception as e:
                print(f"Skipping card due to error: {str(e)}")
                continue

        output = {
            "total_flights": len(results),
            "flights": results
        }

        with open("flight_data.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=4)
            print(f"Written {num} flights to flight_data.json")

        browser.close()


if __name__ == "__main__":
    run()