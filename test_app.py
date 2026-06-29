from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
import time

driver = webdriver.Chrome()
driver.get("http://localhost:8501")

wait = WebDriverWait(driver, 20)

print("Opening App...")


username = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='text']")))
password = wait.until(EC.presence_of_element_located((By.XPATH, "//input[@type='password']")))

username.send_keys("testuser")
password.send_keys("1234")

buttons = wait.until(EC.presence_of_all_elements_located((By.TAG_NAME, "button")))
for btn in buttons:
    if btn.text.strip() == "Login":
        btn.click()
        break

time.sleep(8)

print("Login Done")


try:
    # Amount
    amount = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//input")))
    amount[2].send_keys("500")   # Amount field
    amount[3].send_keys("1")     # Step

    # URL field (last input)
    amount[-1].send_keys("https://safe-site.com")

    # CLICK PROCESS TRANSACTION
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for btn in buttons:
        if "Process Transaction" in btn.text:
            btn.click()
            break

    time.sleep(5)

    page = driver.page_source

    if "Transaction Successful" in page:
        print("Test Deposit Passed")
    else:
        print("Test Deposit Failed")

except Exception as e:
    print("Deposit Error:", e)


try:
    # SELECT WITHDRAW FROM DROPDOWN
    dropdown = wait.until(EC.presence_of_element_located((By.TAG_NAME, "select")))
    select = Select(dropdown)
    select.select_by_visible_text("Withdraw")

    time.sleep(2)

    # ENTER AMOUNT
    withdraw_input = wait.until(EC.presence_of_element_located((By.XPATH, "//input")))
    withdraw_input.clear()
    withdraw_input.send_keys("100")

    # CLICK WITHDRAW BUTTON
    buttons = driver.find_elements(By.TAG_NAME, "button")
    for btn in buttons:
        if btn.text.strip() == "Withdraw":
            btn.click()
            break

    time.sleep(5)

    page = driver.page_source

    if "Withdraw Successful" in page:
        print("Test Withdraw Passed")
    else:
        print("Test Withdraw Failed")

except Exception as e:
    print("Withdraw Error:", e)


print("All Functional Tests Completed")

time.sleep(3)
driver.quit()