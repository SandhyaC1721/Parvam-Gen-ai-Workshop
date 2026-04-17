import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

# Step 1: Create Employee Data (salary starts empty)
data = {
    "Emp_ID": list(range(101, 116)),  # 15 employees
    "Name": ["John", "Alice", "Bob", "David", "Emma", "Sophia", "Liam", "Olivia", "Noah", "Ava",
             "Ethan", "Mia", "James", "Isabella", "Lucas"],
    "Age": [28, 32, 45, 29, 35, 30, 26, 27, 40, 31, 33, 29, 38, 36, 34],
    "Department": ["HR", "IT", "Finance", "IT", "HR", "Finance", "IT", "HR", "Finance", "IT",
                   "HR", "Finance", "IT", "HR", "Finance"],
    "Salary": [None] * 15,  # initially empty
    "Joining_Date": ["2020-01-15", "2019-03-10", "2018-07-23", "2021-05-12", "2017-11-01",
                     "2020-09-18", "2019-12-05", "2021-02-20", "2016-08-30", "2018-04-14",
                     "2017-06-25", "2020-10-10", "2019-01-01", "2021-07-07", "2018-12-12"]
}

# Step 2: Create DataFrame
df = pd.DataFrame(data)

# Step 3: Save to CSV
df.to_csv("employees.csv", index=False)
print("Employee CSV file created successfully!")

# Step 4: Function to generate neat PDF for a given employee
def generate_pdf(employee):
    file_name = f"{employee['Name']}_details.pdf"
    doc = SimpleDocTemplate(file_name, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    # Title
    title = Paragraph("Employee Details Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    # Table data
    data = [
        ["Employee ID", employee["Emp_ID"]],
        ["Name", employee["Name"]],
        ["Age", employee["Age"]],
        ["Department", employee["Department"]],
        ["Salary", employee["Salary"]],
        ["Joining Date", employee["Joining_Date"]],
    ]

    table = Table(data, colWidths=[150, 250])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))

    elements.append(table)

    # Build PDF
    doc.build(elements)
    print(f"PDF generated: {file_name}")
    return file_name

# Step 5: Search employee by name and update salary
name_input = input("Enter employee name: ")
employee = df[df["Name"].str.lower() == name_input.lower()]

if not employee.empty:
    emp_index = employee.index[0]
    salary_input = float(input(f"Enter salary for {name_input}: "))
    df.at[emp_index, "Salary"] = salary_input

    emp_details = df.iloc[emp_index].to_dict()
    print("\nEmployee Found:\n", emp_details)
    pdf_file = generate_pdf(emp_details)

    # Save updated CSV
    df.to_csv("employees.csv", index=False)

    print(f"Open the file '{pdf_file}' in your folder to view the PDF.")
else:
    print("Employee not found!")
