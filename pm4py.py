
import pandas as pd
import pm4py


# Read CSV file
file_path = ("/Users/yikeliu/python-seminar/File/venv314/combined_events_20260608_155527.csv")

## Read data
df = pd.read_csv(file_path)


# Clean event names
df["event"] = df["event"].astype(str).str.strip()

# Fix inconsistent spaces / underscores
df["event"] = df["event"].str.replace("__", "_", regex=False)
df["event"] = df["event"].str.replace("Conveyer", "Conveyor", regex=False)


# 3. Extract lifecycle information from event names
# Example:
# "Arrive - Start" -> activity = "Arrive", lifecycle = "start"
# "Arrive - End"   -> activity = "Arrive", lifecycle = "complete"

df["lifecycle"] = "complete"

df.loc[df["event"].str.contains("Start", case=False, na=False), "lifecycle"] = "start"
df.loc[df["event"].str.contains("End", case=False, na=False), "lifecycle"] = "complete"


#  Create a cleaned activity name
# Remove Start / End and possible color suffixes from the activity name
df["activity"] = df["event"]

df["activity"] = df["activity"].str.replace(r"\s*-\s*Start.*$", "", regex=True)
df["activity"] = df["activity"].str.replace(r"\s*-\s*End.*$", "", regex=True)
df["activity"] = df["activity"].str.strip()


#  Convert time_ms into a datetime timestamp
# PM4Py requires a real datetime column
df["timestamp"] = pd.to_datetime(df["time_ms"], unit="ms")

# Keep full data for possible duration / performance analysis
df_performance = df.copy()


#  For process discovery, use only complete events
# This avoids treating "Start" and "End" as two separate process steps
df_model = df[df["lifecycle"] == "complete"].copy()


#  Format the dataframe
# Map your CSV column names: CaseID -> case_id, Activity -> activity_key, StartTimestamp -> timestamp_key
event_log = pm4py.format_dataframe(
    df_model,
    case_id="case_id",
    activity_key="activity",
    timestamp_key="timestamp"
)


#  Discover Petri Net (Using Inductive Miner algorithm)
net, initial_marking, final_marking = pm4py.discover_petri_net_inductive(event_log)

#  Visualize and generate the Petri Net in PyCharm
pm4py.view_petri_net(net, initial_marking, final_marking)

