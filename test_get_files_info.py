from functions.get_files_info import get_files_info

print("Results for 'current' directory:")
print(get_files_info("calculator", "."))
print("Results for '/bin' directory:")
print(get_files_info("calculator", "pkg"))
print("Results for '../' directory:")
print(get_files_info("calculator", "/bin"))
print("Results for 'main.py' directory:")
print(get_files_info("calculator", "../"))