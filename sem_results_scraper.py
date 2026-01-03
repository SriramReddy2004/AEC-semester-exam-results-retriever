import selenium.webdriver as webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


class SemesterResultsScraper:

    def __init__(self, roll_number):
        self.roll_number = roll_number

        chrome_options = Options()
        chrome_options.binary_location = "/usr/bin/chromium-browser"
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--disable-gpu")
        # chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")

        self.driver = webdriver.Chrome(
            service = Service(ChromeDriverManager().install()),
            options = chrome_options
        )
        self.wait = WebDriverWait(self.driver, 300)

    def wait_visible(self, by, value):
        return self.wait.until(EC.visibility_of_element_located((by, value)))

    def wait_clickable(self, by, value):
        return self.wait.until(EC.element_to_be_clickable((by, value)))

    # ------------------ CORE STEPS ------------------

    def login(self):
        self.driver.get("https://examsection.aec.edu.in/")
        self.driver.maximize_window()

        self.wait_clickable(By.ID, "lnkLogins").click()
        self.wait_clickable(By.ID, "lnkStudent").click()

        self.wait_visible(By.ID, "txtUserId").send_keys(self.roll_number)
        self.wait_visible(By.ID, "txtPwd").send_keys(self.roll_number)

        self.wait_clickable(By.ID, "btnLogin").click()

    def fetch_summary(self):
        return {
            "Final CGPA": self.wait_visible(
                By.ID, "ctl00_cpStudCorner_lblFinalCGPA"
            ).text.split()[-1],
            "Credits Obtained": self.wait_visible(
                By.ID, "ctl00_cpStudCorner_lblCreditsObtained"
            ).text.split()[-1],
            "Due Subjects": self.wait_visible(
                By.ID, "ctl00_cpStudCorner_lblDueSubjects"
            ).text.split()[-1],
        }

    def open_overall_marks(self):
        self.driver.get(
            "https://examsection.aec.edu.in/StudentLogin/Student/OverallMarksSemwise.aspx"
        )

    def click_latest_semester(self):
        btn = self.wait_clickable(
            By.XPATH, "(//input[contains(@value,'SEMESTER')])[last()]"
        )

        semester = btn.get_attribute("value")
        self.driver.execute_script("arguments[0].click();", btn)

        self.wait_visible(By.ID, "ctl00_cpStudCorner_grdSemwise")
        self.wait.until(
            EC.presence_of_element_located(
                (By.XPATH, "//table[@id='ctl00_cpStudCorner_grdSemwise']//tr[td]")
            )
        )
        return semester

    def scrape_table(self):
        table = self.wait_visible(By.ID, "ctl00_cpStudCorner_grdSemwise")
        rows = table.find_elements(By.XPATH, ".//tr[position() > 1]")

        data = []
        for row in rows:
            cols = row.find_elements(By.TAG_NAME, "td")
            data.append({
                "Sl No": cols[0].text.strip(),
                "Course Code": cols[2].text.strip(),
                "Course Name": cols[3].text.strip(),
                "Month & Year": cols[4].text.strip(),
                "Grade": cols[5].text.strip(),
                "Credits": cols[6].text.strip(),
                "Status": cols[7].text.strip(),
            })
        return data

    # ------------------ PUBLIC API ------------------

    def get_marks(self):
        try:
            self.login()
            self.open_overall_marks()
            summary = self.fetch_summary()
            semester = self.click_latest_semester()
            table = self.scrape_table()

            return {
                "roll": self.roll_number,
                "summary": summary,
                "semester": semester,
                "table": table
            }
        finally:
            self.driver.quit()
