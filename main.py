import csv
from dataclasses import dataclass
from datetime import datetime


    
currency_tokens=["ksh","kes","shilling","shillings","sh","kshs"]
def parse_amount(amount_str:str):
    cleaned_amount = amount_str.lower().strip().replace(',', '')
    for  token in currency_tokens:
        cleaned_amount = cleaned_amount.replace(token, '')
    try:
        return float(cleaned_amount)
    except ValueError:
        raise ValueError(f"Invalid amount format: {amount_str}")

def parse_date(raw_date:str):
    # Assuming the date is in the format "dd/mm/yyyy" or "dd-mm-yyyy"
    for fmt in ("%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d", "%Y-%m-%d"):
        try:
            return datetime.strptime(raw_date, fmt).date()
        except ValueError:
            continue
    raise ValueError(f"Invalid date format: {raw_date}")

def normalise_type(tx_type:str):
    tx_type=tx_type.lower()
    return tx_type

@dataclass
class transaction:
    id:str
    amount:float
    date:str
    tx_type:str
    description:str

def load_transactions():
    transactions = []
    with open('transactions.csv', 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if len(row) < 3:
                continue  # Skip rows that don't have enough columns
            tx_id, amount_str, date_str = row['id'], row['amount'], row['date']
            try:
                amount = parse_amount(amount_str)
                date = parse_date(date_str)
                tx_type = normalise_type(row['type']) if 'type' in row else "unknown"
                description = row['description'] if 'description' in row else "unknown"
                transactions.append(transaction(id=tx_id, amount=amount, date=date, tx_type=tx_type, description=description))
            except ValueError as e:
                print(f"Skipping transaction {tx_id} due to error: {e}")
    return transactions
def rejected_transactions():
    rejected = []
    with open('transactions.csv', 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if len(row) < 3:
                rejected.append(row)
                continue  # Skip rows that don't have enough columns
            tx_id, amount_str, date_str = row['id'], row['amount'], row['date']
            try:
                parse_amount(amount_str)
                parse_date(date_str)
            except ValueError as e:
                rejected.append(row)
    return rejected

def save_transactions():
    transactions=load_transactions()
    with open ("cleaned transactions.csv","w",newline="") as file:
        writer = csv.DictWriter(file, fieldnames=['id', 'amount', 'date', 'tx_type', 'description'])
        writer.writeheader()
        for transaction in transactions:
            writer.writerow({
                'id': transaction.id,
                'amount': transaction.amount,
                'date': transaction.date,
                'tx_type': transaction.tx_type,
                'description': transaction.description
            })
    return transactions
    print(f"Saved {len(transactions)} transactions to 'cleaned transactions.csv'")
        
def get_expenses():
    expenses=[]
    transactions=load_transactions()
    for sent in transactions:
        if sent.tx_type=="sent":
            expenses.append(sent.amount)
    return expenses

def mean_expenses():
    expenses=get_expenses()
    return sum(expenses)/len(expenses)
# print (f"Mean expenses: {mean_expenses()}")

def median_expenses():
    expenses=get_expenses()
    expenses.sort()
    middle = len(expenses)
    if middle % 2 ==0:
        median =(expenses[middle//2 -1] + expenses[middle//2])/2
    else:
        median = expenses[middle//2]
    return median


def standard_deviationexpenses():
    expenses=get_expenses()
    mean = mean_expenses()
    variance= [ (expense - mean) ** 2 for expense in expenses ]
    standard_deviation = sum(variance) / len(expenses) ** 0.5
    return standard_deviation

def total_received():
    total_received= []
    transactions=load_transactions()
    for recieved in transactions:
        if recieved.tx_type=="received":
            total_recieved.append(recieved.amount)
    return sum(total_recieved)

def net_balance():
    total_sent = sum(get_expenses())
    total_received = total_recieved()
    return total_received - total_sent

def classify_description():
    for transaction in load_transactions():
        description = transaction.description.lower()
        categories = {
    "food": 0,
    "transport": 0,
    "utilities": 0,
    "housing": 0,
    "other": 0
            }
    if "naivas" in description or "carrefour" or "java" in description:
        categories["food"] += transaction.amount
    elif "uber" in description or "bolt" in description:
        categories["transport"] += transaction.amount  
    elif "kplc" or "safaricom" in description:
        categories["utilities"] += transaction.amount
    elif "rent" in description or "landlord" in description:
        categories["housing"] += transaction.amount
    else:
        categories["other"] += transaction.amount

def generate_monthlysummary():
    monthly_summary = {}
    for transaction in load_transactions():
        monthly_key = transaction.date.strftime("%Y-%m")
        if monthly_key not in monthly_summary:
            monthly_summary[monthly_key] = {
                "total_sent": 0,
                "total_received": 0,
                "net_balance": 0
            }
        if transaction.tx_type == "sent":
            monthly_summary[monthly_key]["total_sent"] += transaction.amount
        elif transaction.tx_type == "received":
            monthly_summary[monthly_key]["total_received"] += transaction.amount
        monthly_summary[monthly_key]["net_balance"] = monthly_summary[monthly_key]["total_received"] - monthly_summary[monthly_key]["total_sent"]
    return monthly_summary

def generate_report():
    report = {
        "total_sent": sum(get_expenses()),
        "total_received": total_recieved(),
        "net_balance": net_balance(),
        "mean_expenses": mean_expenses(),
        "median_expenses": median_expenses(),
        "standard_deviation_expenses": standard_deviationexpenses(),
        "monthly_summary": generate_monthlysummary()
    }
    with open("report.txt", "w") as file:
        file.write("Financial Report\n")
        file.write("================\n")
        file.write(f"Total Sent: {report['total_sent']}\n")
        file.write(f"Total Received: {report['total_received']}\n")
        file.write(f"Net Balance: {report['net_balance']}\n")
        file.write(f"Mean Expenses: {report['mean_expenses']}\n")
        file.write(f"Median Expenses: {report['median_expenses']}\n")
        file.write(f"Standard Deviation of Expenses: {report['standard_deviation_expenses']}\n")
        file.write("\nMonthly Summary:\n")
        for month, summary in report["monthly_summary"].items():
            file.write(f"{month}: Total Sent: {summary['total_sent']}, Total Received: {summary['total_received']}, Net Balance: {summary['net_balance']}\n")
    return report

def main():
    save_transactions()
    generate_report()
    print("Report generated and saved to 'report.txt'.")

if __name__ == "__main__":
    main()

