import streamlit as st
import pandas as pd
import os
from datetime import date

st.title("Reminder App")
FILE_NAME = "tasks.csv"


if os.path.exists(FILE_NAME):
    tasks = pd.read_csv(FILE_NAME)
else:
    tasks = pd.DataFrame(columns=["task", "due_date", "remind_before", "detail"])

if not tasks.empty:
    tasks["due_date"] = pd.to_datetime(tasks["due_date"]).dt.strftime("%Y-%m-%d")

task = st.text_input("Task Name")

due_date = st.date_input("Due Date")

remind_before = st.selectbox("Remind Me Before", ["None", 1, 3, 7])

detail = st.text_area("Task Detail")

#add tasks

if st.button("Add Task"):

    if task.strip() == "":
        st.error("Task name is required.")

    else:
        new_task = pd.DataFrame([{
            "task": task,
            "due_date": due_date.strftime("%Y-%m-%d"),
            "remind_before": remind_before,
            "detail": detail
        }])

        # 元の表に追加
        tasks = pd.concat(
            [tasks, new_task],
            ignore_index=True
        )

        # CSVに保存
        tasks.to_csv(FILE_NAME, index=False)

        st.success("Task saved!")

if not tasks.empty:

    tasks["days_left"] = (
        pd.to_datetime(tasks["due_date"])
        - pd.Timestamp(date.today())
    ).dt.days

    def get_status(days_left):

        if days_left < 0:
            return "🔴 Overdue"

        elif days_left == 0:
            return "🔴 Due Today"

        elif days_left <= 3:
            return "🟡 Due Soon"

        else:
            return "🟢 Upcoming"
    tasks["status"] = tasks["days_left"].apply(get_status)

    tasks = tasks.sort_values("days_left")

#Reminder
st.header("Reminder Today")

if not tasks.empty:
    reminder_number = pd.to_numeric(tasks["remind_before"], errors="coerce")
    reminder_tasks = tasks[(tasks["remind_before"] != "None") & (tasks["days_left"] == reminder_number)]

    if not reminder_tasks.empty:

        st.warning("You have tasks that need reminders today.")

        st.dataframe(
            reminder_tasks[["task", "due_date", "days_left", "detail"]]
        )

    else:

        st.write("No reminders today.")

#Tasks
st.header("Upcoming Tasks")

if not tasks.empty:

    upcoming_tasks = tasks[tasks["days_left"] >= 0]

    display_upcoming = upcoming_tasks[
        ["task", "due_date", "days_left", "status", "detail"]
    ]

    st.dataframe(display_upcoming)

else:

    st.write("No upcoming tasks.")

# Past Tasks
st.header("Past Tasks")

if not tasks.empty:

    past_tasks = tasks[
        (tasks["days_left"] < 0) &
        (tasks["days_left"] >= -30)
    ]

    display_past = past_tasks[
        ["task", "due_date", "days_left", "status", "detail"]
    ]

    st.dataframe(display_past)

else:

    st.write("No past tasks.")

# Delete Task
st.header("Delete Task")

if not tasks.empty:

    task_to_delete = st.selectbox(
        "Select Task To Delete",
        tasks["task"]
    )

    if st.button("Delete Task"):

        tasks = tasks[tasks["task"] != task_to_delete]

        tasks.to_csv(FILE_NAME, index=False)

        st.success("Task deleted!")
        st.rerun()

else:

    st.write("No tasks to delete.")