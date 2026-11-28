
courses = [f"module_{i}" for i in range(10)]
actual_courses = ["General", "Ana", "NPVP", "GTI", "RA", "Español"]
for i in range(len(actual_courses)):
    courses[i] = actual_courses[i]

db_updated_flag = False