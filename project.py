# All libraries used by this program
import pandas
import matplotlib.pyplot as chart
import os
import calendar
from tabulate import tabulate
from colorama import Fore, init
from datetime import datetime
from pathlib import Path

# colorama initialization
init(autoreset = True)

# List of category options
categories = [
    "Food",
    "Housing",
    "Debts",
    "Transport",
    "Services",
    "Entertainment",
    "Healthcare",
    "Education",
    "Investments",
    "Clothing",
    "Hygiene",
    "Technology",
    "Other"
]

# Dictionary of months
months = {
    "january": 1, "february": 2, "march": 3, "april": 4, "may": 5, "june": 6,
    "july": 7, "august": 8, "september": 9, "october": 10, "november": 11, "december": 12
}

# Function that loads a CSV file or creates a new one if it doesn't exists
def load_expenses(file_name):
    file = Path(file_name)

    # If file exists reads it
    if file.exists():
        return pandas.read_csv(file)

    # If it doesn't exists then creates one with date, amount, category and description of the expense
    else:
        return pandas.DataFrame(columns = ["ID", "Date", "Amount", "Category", "Description"])

# Save expenses data in a CSV file
def save_expenses(df, file_name):
    df.to_csv(file_name, index = False)

# Loads budget if it exists in a .txt file or creates a new one with an input
def load_budget(force_change = False):
    if not force_change and os.path.exists("budget.txt"):
        with open("budget.txt", "r") as txt:
            content = txt.read().strip()
            try:
                return int(content)
            except ValueError:
                pass

    while True:
        try:
            budget = int(input("\nEnter your monthly budget: $"))
            if budget > 0:
                save_budget(budget)
                return budget
            print(Fore.YELLOW + "Please enter a budget greater than 0")
            continue
        except ValueError:
            print(Fore.RED + "Budget must be an integer")
            continue

# Saves the input of budget so the program remebers it the next time
def save_budget(budget):
    with open("budget.txt", "w") as txt:
        txt.write(str(budget))

# Function that applies a better number format to the tables
def format(value):
    return f"${value:,.0f}".replace(",", ".")

# Requests expense amount and adds a new expense to the dictionary
def add_expense(df, file_name):
    date = datetime.now().strftime("%Y-%m-%d")

    # User enters an individual expense amount and the input is validated
    while True:
        try:
            amount = int(input("\nExpense amount: "))
            if amount > 0:
                break
            else:
                print(Fore.RED + "Invalid expense amount")

        except ValueError:
            print(Fore.RED + "Expense must be an integer")

    # Assigns a category to the expense
    cat = select_cat()

    # Adds a description to the expense
    desc = input("Expense description: ").capitalize()

    # Assigns an id to each expense
    if df.empty:
        new_id = 1 # If empty assigns the new expense with id of 1
    else:
        new_id = df["ID"].max() + 1 # Else searches for the max id plus 1 because starts at 0

    # New expense dictionary assignment
    new_expense = {
        "ID": new_id,
        "Date": date,
        "Amount": amount,
        "Category": cat,
        "Description": desc
    }

    # Adds the new expense to the CSV
    df = pandas.concat([df, pandas.DataFrame([new_expense])], ignore_index = True)
    # Saves the changes done to the CSV
    save_expenses(df, file_name)

    # If everything is ok a green message is displayed
    print(Fore.GREEN + "Expense added")

    # Returns the CSV
    return df

# Function that allows the user to delete an expense
def delete_expense(df, file_name):
    if df.empty:
        print(Fore.YELLOW + "There are no expenses to delete")
        return df

    # Table format change
    display_df = df.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
    display_df["Amount"] = display_df["Amount"].apply(format)

    # Displays a table with the expenses and their id to search which to delete
    print(
        tabulate(
            display_df[["ID", "Date", "Amount", "Category", "Description"]],
            headers = "keys",
            tablefmt = "grid",
            showindex = False
        )
    )
    # The user enters the id of the expense to delete and input validation
    while True:
        try:
            id = int(input(Fore.YELLOW + "\nEnter the ID number of the expense to delete: "))
            if id not in df["ID"].values:
                print(Fore.RED + "ID not found please try again")
                continue
            break
        except ValueError:
            print(Fore.RED + "ID must be an integer")
    # Delete expense confirmation, optional but is helpful for avoiding mistakes
    sure = input("Are sure you want to delete this expense? (Y/N):").upper()
    if sure != "Y":
        print(Fore.RED + "\nExpense deletion cancelled")
        return df

    df = df[df["ID"] != id]
    save_expenses(df, file_name)

    print(Fore.GREEN + "\nExpense deleted successfully")
    return df

# Allows the user to chose a defined category
def select_cat():
    print("Category list:")
    # Shows the user the list of available categories
    for i, cat in enumerate(categories, start = 1):
        print(f"{i}. {cat}")

    # User input validation to avoid errors
    while True:
        try:
            option = int(input("\nSelect category using the numbers shown above: "))
            if 1 <= option <= len(categories):
                return categories[option - 1]
            else:
                print("\nEnter a number within the range shown in the list")
        except ValueError:
            print("Must be an integer")

# Total expense calcultation
def calculate_total(df):
    return df["Amount"].sum()

# Calculates the expense by category
def cat_expenses(df):
    return df.groupby("Category")["Amount"].sum()

# Calculates monthly expenses
def monthly_expenses(df):
    df = df.copy()
    # Converts date to datetime to separate by month
    df["Date"] = pandas.to_datetime(df["Date"])
    # Applying the month filter
    df["Month"] = df["Date"].dt.month
    # Total expenses by month
    return df.groupby("Month")["Amount"].sum()

# Shows a summary of total expenses by category
def summary(df, budget):
    # If the dataframe is empty it notifies the user that there are no expenses recorded
    if df.empty:
        print(Fore.YELLOW + "There are no expenses recorded")
        return None

    # Makes sure date column is datetime
    df = df.copy()
    df["Date"] = pandas.to_datetime(df["Date"])

    # Shows total expenses
    total = calculate_total(df)
    print(Fore.YELLOW + f"\nTotal expense was: ${f'{total:,}'.replace(',','.')}")
    print(Fore.YELLOW + f"Your budget is: ${f'{budget:,}'.replace(',','.')}")

    # Table format change
    display_df = df.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
    display_df["Amount"] = display_df["Amount"].apply(format)

    # Shows all recorded expenses
    print(Fore.CYAN + "\nAll recorded expenses: ")
    print(
        tabulate(
            display_df[["ID", "Date", "Amount", "Category", "Description"]],
            headers = "keys",
            tablefmt = "grid",
            showindex = False
        )
    )

    # Alerts the user if expenses have exceeded the budget and shows budget used and porcentage
    percent = (total / budget) * 100
    if percent > 80:
        color = Fore.RED
        print(color + f"Budget used: {percent:.1f}%")
    elif 50 >= percent >= 80:
        color = Fore.YELLOW
        print(color + f"Budget used: {percent:.1f}%")
    else:
        color = Fore.GREEN
        print(color + f"Budget used: {percent:.1f}%")

    if total > budget:
        exceeded = total - budget
        print(Fore.RED + f"The expense exceeded your budget by: ${f'{exceeded:,}'.replace(',', '.')}")

    else:
        left = budget - total
        print(Fore.GREEN + f"The expense is within your budget, remaining budget: ${f'{left:,}'.replace(',', '.')}")

    # Asks the user if they want to filter by month
    filter = input("\nDo you want to see a specific month? (Y/N): ").upper()
    # If the answer is N skips this part
    if filter != "Y":
        return None

    # The user enters the number of the month they want to see the expense and input validation to avoid errors
    while True:
        month_input = input("Enter the number or name of the month to filter expenses (1-12) or like 'march': ").strip().lower()

        # If the input is a number
        if month_input.isdigit():
            month = int(month_input)
            if 1 <= month <= 12:
                break
            else:
                print(Fore.RED + "Invalid month number please try again (1-12)")
                continue

        # If the input is month name
        if month_input in months:
            month = months[month_input]
            break

        print(Fore.RED + "Invalid month, try again\n")

    # Dataframe filter for selected month
    month_df = df[df["Date"].dt.month == month]

    # If the month is empty notifies the user and skips this part
    if month_df.empty:
        print(Fore.YELLOW + "There are no expenses for the selected month")
        return None

    # Shows the total expenses of the month
    total_month = month_df["Amount"].sum()
    print(Fore.YELLOW + f"\nThe total expense of the month {month} was: ${f'{total_month:,}'.replace(',','.')}")
    print(Fore.YELLOW + f"Your budget is: ${f'{budget:,}'.replace(',','.')}")

    # Table format change
    display_df = month_df.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")
    display_df["Amount"] = display_df["Amount"].apply(format)

    # Converts month number to text
    month_text = calendar.month_name[month]

    # All expenses by month
    print(Fore.CYAN + f"\nExpenses for the month {month} ({month_text}): ")
    print(
        tabulate(
            display_df[["ID", "Date", "Amount", "Category", "Description"]],
            headers = "keys",
            tablefmt = "grid",
            showindex = False
        )
    )

# This function shows a menu for adding expenses and view the summary of expenses
def menu():
    print(Fore.CYAN + "\nExpense Organizer Menu")
    print("1. Add expense")
    print("2. Delete expense")
    print("3. Summary")
    print("4. Graph")
    print("5. Change monthly budget")
    print("6. Exit")

# Displays chart to display monthly expenses
def graph(df, budget):
    # If there are no expenses the chart doesn't display
    if df.empty:
        print(Fore.YELLOW + "There are no expenses to display")
        return None

    # Calls the total month expenses
    total_month = monthly_expenses(df)
    if total_month.empty:
        print(Fore.YELLOW + "No monthly data to show")
        return None

    # Creating the chart
    chart.figure()
    # Displays a bar chart with the monthly expenses
    total_month.plot(kind = "bar")

    # Horizontal line used to display the budget
    chart.axhline(
        y = budget,
        linestyle = "--", # If the bars are below the budget means that the expense is whithin the budget, else exceeds the budget
        label = "Monthly Budget"
    )

    chart.title(f"Monthly expenses vs Budget (${budget:,})") # Chart title
    # Axis labels
    chart.xlabel("Month") # X axis for Month
    chart.ylabel("Amount") # Y axis for expense Amount
    chart.legend() # Display legend
    chart.tight_layout() # Design adjustment

    chart.savefig("expenses.png") # Saves the chart
    chart.close() # Closes the chart
    print(Fore.GREEN + "Graph saved as: 'expenses.png'")

def main():
    print(Fore.CYAN + "*** Personal Expense Organizer ***")
    # Inputs the name of the archive and validates the input
    while True:
        file_name = input("Enter the name of the CSV file (example: file.csv): ")

        if not file_name.lower().endswith(".csv"):
            print(Fore.RED + "Error with file extension, must be .csv, try again")
            continue

        if not file_name:
            print(Fore.RED + "File name cannot be empty, try again")

        if not os.path.exists(file_name):
            print(Fore.YELLOW + "The file doesn't exist, a new file will be created")

        break

    # Loads the budget
    budget = load_budget()
    print(Fore.GREEN + f"Your monthly budget is: ${f'{budget:,}'.replace(',','.')}\n")

    # Loads expenses data
    expenses = load_expenses(file_name)

    # Code that makes the menu work
    while True:
        menu() # Calls the menu options
        try:
            select = int(input("\nSelect one of the options with number 1, 2, 3, 4, 5 or 6:\n"))
        except ValueError:
            print(Fore.RED + "\nNumber must be an integer")
            continue

        # Adds a expense when pressing 1
        if select == 1:
            expenses = add_expense(expenses, file_name)
            continue

        # Deletes a expense when pressing 2
        elif select == 2:
            expenses = delete_expense(expenses, file_name)
            continue

        # Shows a summary when pressing 3
        elif select == 3:
            if expenses.empty:
                print(Fore.YELLOW + "\nThere are no expenses registered yet")
            else:
                summary(expenses, budget)
            continue

        # Show monthly expense graph when pressing 4
        elif select == 4:
            graph(expenses, budget)
            continue

        # Changes monthly budget when pressing 5
        elif select == 5:
            budget = load_budget(force_change = True)
            print(Fore.GREEN + "\nBudget updated successfully")
            print(Fore.GREEN + f"Your monthly budget is: ${f'{budget:,}'.replace(',','.')}\n")
            continue

        # Leaves the program when pressing 6
        elif select == 6:
            print(Fore.YELLOW + "\nLeaving the program")
            break
        else:
            print(Fore.RED + "\nInvalid option")


if __name__ == "__main__":
    main()
