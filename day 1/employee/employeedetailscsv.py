import pandas as pd
import matplotlib.pyplot as plt

# Step 1: Create Employee Data
data = {
    "Emp_ID": [101, 102, 103, 104, 105],
    "Name": ["John", "Alice", "Bob", "David", "Emma"],
    "Department": ["HR", "IT", "Finance", "IT", "HR"],
    "Salary": [40000, 60000, 45000, 70000, 50000]
}

# Step 2: Create DataFrame
df = pd.DataFrame(data)

# Step 3: Save to CSV
df.to_csv("employees.csv", index=False)
print("Employee CSV file created successfully!")

# Step 4: Read CSV file
df = pd.read_csv("employees.csv")

print("\n--- Full Employee Data ---")
print(df)

# Step 5: Selecting Data
print("\n--- Select Name Column ---")
print(df["Name"])

print("\n--- Select Name & Salary ---")
print(df[["Name", "Salary"]])

print("\n--- Select First Row ---")
print(df.iloc[0])

# Step 6: Filtering Data
print("\n--- Employees with Salary > 50000 ---")
filtered = df[df["Salary"] > 50000]
print(filtered)

# Step 7: Add New Column
df["Bonus"] = df["Salary"] * 0.10
print("\n--- After Adding Bonus Column ---")
print(df)

# Step 8: Basic Operations
print("\n--- Salary Statistics ---")
print("Average Salary:", df["Salary"].mean())
print("Maximum Salary:", df["Salary"].max())
print("Minimum Salary:", df["Salary"].min())

# Step 9: Graphical Representation
# Bar chart of Salary by Employee
plt.figure(figsize=(8, 5))
plt.bar(df["Name"], df["Salary"], color="skyblue")
plt.title("Employee Salaries")
plt.xlabel("Employee")
plt.ylabel("Salary")
plt.show()

# Step 10: Department-wise Average Salary
dept_avg = df.groupby("Department")["Salary"].mean()
plt.figure(figsize=(6, 4))
dept_avg.plot(kind="bar", color="orange")
plt.title("Average Salary by Department")
plt.xlabel("Department")
plt.ylabel("Average Salary")
plt.show()

# Step 11: Salary vs Bonus Scatter Plot
plt.figure(figsize=(6, 4))
plt.scatter(df["Salary"], df["Bonus"], color="green")
plt.title("Salary vs Bonus")
plt.xlabel("Salary")
plt.ylabel("Bonus")
plt.show()
