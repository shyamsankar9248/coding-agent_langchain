
# TO FIND THE PATH OF THE FOLDER
#==================================#

# from pathlib import Path
# print(Path.cwd()/'workspace')



#    TO ADD COLORS IN THE TERIMINAL
#=========================================#

DIM, GREEN, RED, BOLD, RESET = (
    "\033[2m",
    "\033[32m",
    "\033[31m",
    "\033[1m",
    "\033[0m"
)

# print(f'{RED} {BOLD} HELLO {RESET}')




def show_todos(todos: list):

    icons = {
        "pending": "[ ]",
        "in_progress": "[~]",
        "completed": "[x]"
    }

    print(f"\n{BOLD}Todos{RESET}")

    for t in todos:

        color = (
            GREEN if t["status"] == "completed"
            else YELLOW if t["status"] == "in_progress"
            else DIM
        )

        print(f" {color}{icons[t['status']]} {t['content']}{RESET}")

    print()