#Inferrential Statistics modelling
import sqlite3
import numpy as np
import pandas as pd
from IPython.display import display
import math
import matplotlib.pyplot as plt

#Connect
conn = sqlite3.connect('nhsDB.db')

#Cancellations by city chi-squared test#

#Raw appointment data
detail_sql = """
SELECT
    ad.addressCity AS city,
    CASE WHEN a.appointmentStatus = 'Cancelled' THEN 1 ELSE 0 END AS cancelled
FROM Appointment AS a
JOIN Hospital AS h ON a.appointmentHospitalID = h.hospitalID
JOIN Address AS ad ON h.hospitalAddressID   = ad.addressID
"""
df = pd.read_sql_query(detail_sql, conn)

contingency = pd.crosstab(df['city'], df['cancelled']).to_numpy()

def chi2_stat(table):
    exp = np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()
    return ((table - exp) ** 2 / exp).sum()

obs = chi2_stat(contingency)
dof = (contingency.shape[0] - 1) * (contingency.shape[1] - 1)

# normal approx p-value
z = (obs - dof) / math.sqrt(2*dof)
p_norm = 0.5 * math.erfc(z / math.sqrt(2))

print("\nPercentage of Cancellations by City:")
print(f"Chi²: {obs:.2f}, df: {dof}, approx p-value: {p_norm:.6f}")

#Graphing
city_stats = """
SELECT 
    ad.addressCity AS city,
    CASE WHEN a.appointmentStatus='Cancelled' THEN 1 ELSE 0 END AS cancelled
FROM Appointment a
JOIN Hospital  h  ON h.hospitalID       = a.appointmentHospitalID
JOIN Address   ad ON ad.addressID       = h.hospitalAddressID
"""
df_city = pd.read_sql_query(city_stats, conn)

summary_city = df_city.groupby('city')['cancelled'].agg(['mean','count']).reset_index()
summary_city = summary_city.rename(columns={'mean':'cancellation_rate_%','count':'appointments'})
summary_city['cancellation_rate_%'] *= 100

plt.figure(figsize=(8,10))
plt.barh(summary_city_sorted['city'], summary_city_sorted['cancellation_rate_%'])
plt.xlabel('Cancellation rate (%)')
plt.ylabel('City')
plt.title('Cancellations by city')
plt.xlim(8, 11)  # zoom in
plt.tight_layout()
plt.show()

#Cancellations by hospital department chi-squared test

#Raw appointment data
detail_sql = """
SELECT
    d.departmentName AS department,
    CASE WHEN a.appointmentStatus = 'Cancelled' THEN 1 ELSE 0 END AS cancelled
FROM Appointment AS a
JOIN Hospital AS h ON a.appointmentHospitalID = h.hospitalID
JOIN Department AS d ON h.hospitalID   = d.departmentHospitalID
"""
df = pd.read_sql_query(detail_sql, conn)

contingency = pd.crosstab(df['department'], df['cancelled']).to_numpy()

def chi2_stat(table):
    exp = np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()
    return ((table - exp) ** 2 / exp).sum()

obs = chi2_stat(contingency)
dof = (contingency.shape[0] - 1) * (contingency.shape[1] - 1)

# normal approx p-value
z = (obs - dof) / math.sqrt(2*dof)
p_norm = 0.5 * math.erfc(z / math.sqrt(2))

print("\nPercentage of Cancellations by Department:")
print(f"Chi²: {obs:.2f}, df: {dof}, approx p-value: {p_norm:.6f}")

#Graphing
dept_stats = """
SELECT 
    d.departmentName AS department,
    CASE WHEN a.appointmentStatus='Cancelled' THEN 1 ELSE 0 END AS cancelled
FROM Appointment AS a
JOIN Hospital AS h ON a.appointmentHospitalID = h.hospitalID
JOIN Department AS d ON h.hospitalID   = d.departmentHospitalID
"""
df_dept = pd.read_sql_query(dept_stats, conn)

summary_dept = df_dept.groupby('department')['cancelled'].agg(['mean','count']).reset_index()
summary_dept = summary_dept.rename(columns={'mean':'cancellation_rate_%','count':'appointments'})
summary_dept['cancellation_rate_%'] *= 100

plt.figure(figsize=(8,10))
plt.barh(summary_dept['department'], summary_dept['cancellation_rate_%'])
plt.xlabel('Cancellation rate (%)')
plt.ylabel('Department')
plt.title('Cancellations by Department')
plt.xlim(8, 11)  # zoom in
plt.tight_layout()
plt.show()

#Cancellations by month chi-squared test#
month_sql = """
SELECT 
    strftime('%m', a.appointmentDate) AS month_num,
    CASE WHEN a.appointmentStatus = 'Cancelled' THEN 1 ELSE 0 END AS cancelled
FROM Appointment a
"""

df_month = pd.read_sql_query(month_sql, conn)

# Map numeric month to names
month_map = { 
    '01': 'January',
    '02': 'February',
    '03': 'March',
    '04': 'April',
    '05': 'May',
    '06': 'June',
    '07': 'July',
    '08': 'August',
    '09': 'September',
    '10': 'October',
    '11': 'November',
    '12': 'December'
}
df_month['month_name'] = df_month['month_num'].map(month_map)

contingency = pd.crosstab(df_month['month_name'], df_month['cancelled']).to_numpy()

def chi2_stat(table):
    exp = np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()
    return ((table - exp) ** 2 / exp).sum()

obs = chi2_stat(contingency)
dof = (contingency.shape[0] - 1) * (contingency.shape[1] - 1)

# normal approx p-value (instant, no installs)
z = (obs - dof) / math.sqrt(2*dof)
p_norm = 0.5 * math.erfc(z / math.sqrt(2))

print("\nPercentage of Cancellations by Month:")
print(f"Chi²: {obs:.2f}, df: {dof}, approx p-value: {p_norm:.6f}")

#graphing
month_stats = """
SELECT 
    strftime('%m', a.appointmentDate) AS month_num,
    CASE WHEN a.appointmentStatus='Cancelled' THEN 1 ELSE 0 END AS cancelled
FROM Appointment a
"""
df_month = pd.read_sql_query(month_stats, conn)

month_map = {
    '01':'January','02':'February','03':'March','04':'April','05':'May','06':'June',
    '07':'July','08':'August','09':'September','10':'October','11':'November','12':'December'
}
df_month['month_name'] = df_month['month_num'].map(month_map)

# keep calendar order (not alphabetical)
month_order = ['January','February','March','April','May','June',
               'July','August','September','October','November','December']
df_month['month_name'] = pd.Categorical(df_month['month_name'], categories=month_order, ordered=True)

summary_month = df_month.groupby('month_name')['cancelled'].agg(['mean','count']).reset_index()
summary_month = summary_month.rename(columns={'mean':'cancellation_rate_%','count':'appointments'})
summary_month['cancellation_rate_%'] *= 100

plt.figure(figsize=(8,5))
plt.bar(summary_month_sorted['month_name'], summary_month_sorted['cancellation_rate_%'])
plt.xticks(rotation=45)
plt.ylabel('Cancellation rate (%)')
plt.title('Cancellations by month')
plt.ylim(8, 11)  # zoom in so bars fill the space
plt.tight_layout()
plt.show()
