import sqlite3
import pandas as pd
from IPython.display import display

conn = sqlite3.connect('nhsDB.db') #Connecting to the finished database
pd.set_option('display.max_columns', None)

#Part (a) - Distribution of Hospitals Across Cities
queryA = """
SELECT
  a.addressCity AS city,
  COUNT(h.hospitalID) AS hospital_count
FROM Hospital as h
JOIN Address as a
  ON h.hospitalAddressID = a.addressID --making sure to select the correct city for the hospital from the address table
GROUP BY a.addressCity
ORDER BY hospital_count DESC;
"""
df_cities = pd.read_sql_query(query_a, conn)
print("Distribution of Hospitals by City")
display(df_cities) #using display so that the table is neat
print("\n")

#Part (b) - Hospital details, department count and preferred‐patient count
queryB = """
--Departments per hospital
WITH dept_counts AS (
  SELECT
    h.hospitalID,
    COUNT(DISTINCT d.departmentID) AS deptCount
  FROM Department as d
  JOIN Hospital as h
      ON h.hospitalID = d.departmentHospitalID
  GROUP BY h.hospitalID
),
--Preferred patients per hospital
pref_counts AS (
  SELECT
    patientPreferredHospitalID AS hospitalID,
    COUNT(DISTINCT p.patientID) AS preferredPatients
  FROM Patient AS p
  WHERE patientPreferredHospitalID IS NOT NULL
  GROUP BY patientPreferredHospitalID
)
SELECT
  h.hospitalID,
  h.hospitalName,
  a.addressCity AS city, -- Getting the city from the address table
  COALESCE(d.deptCount, 0) AS deptCount,
  COALESCE(p.preferredPatients, 0) AS preferredPatients
FROM Hospital h
JOIN Address as a
  ON h.hospitalAddressID = a.addressID
LEFT JOIN dept_counts d
  ON d.hospitalID = h.hospitalID
LEFT JOIN pref_counts p
  ON p.hospitalID = h.hospitalID
ORDER BY preferredPatients DESC, a.addressCity, h.HospitalName; --ordering by number of preferred patients
"""

df_details = pd.read_sql_query(query_b, conn)
print("Hospital Details with Departments & Preferred Patients")
display(df_details.style.set_table_attributes("style='display:inline'")) #this table is long, so we need to make sure we can scroll through them rather than pandas concatenating the table automatically

conn.close()
