import { useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";

type Astronaut = {
  name: string;
  dob: string;
  birthplace: string;
  university_name: string;
};

type Mission = {
  mission_name: string;
  ship_name?: string | null;
  mission_start_date?: string | null;
  mission_end_date?: string | null;
};

type MissionAssignment = {
  mission_name: string;
  astronaut_name: string;
  ship_name?: string | null;
  mission_start_date?: string | null;
  mission_end_date?: string | null;
};

const API_BASE = "http://127.0.0.1:8004/api/v1";

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });

  if (!response.ok) {
    const body = await response.text();
    throw new Error(body || `Request failed (${response.status})`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

function App() {
  const [astronauts, setAstronauts] = useState<Astronaut[]>([]);
  const [missions, setMissions] = useState<Mission[]>([]);
  const [selectedMission, setSelectedMission] = useState<string>("");
  const [assignments, setAssignments] = useState<MissionAssignment[]>([]);
  const [error, setError] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(false);

  const [astronautForm, setAstronautForm] = useState<Astronaut>({
    name: "",
    dob: "",
    birthplace: "",
    university_name: "",
  });
  const [missionForm, setMissionForm] = useState<Mission>({
    mission_name: "",
    ship_name: "",
    mission_start_date: "",
    mission_end_date: "",
  });
  const [assignmentAstronaut, setAssignmentAstronaut] = useState<string>("");

  const astronautOptions = useMemo(
    () => astronauts.map((a) => a.name).sort(),
    [astronauts],
  );

  async function loadAstronauts() {
    const data = await api<{ items: Astronaut[] }>("/astronauts");
    setAstronauts(data.items);
  }

  async function loadMissions() {
    const data = await api<{ items: Mission[] }>("/missions");
    setMissions(data.items);
    if (!selectedMission && data.items.length > 0) {
      setSelectedMission(data.items[0].mission_name);
    }
  }

  async function loadAssignments(missionName: string) {
    if (!missionName) {
      setAssignments([]);
      return;
    }
    const data = await api<{ items: MissionAssignment[] }>(
      `/missions/${encodeURIComponent(missionName)}/astronauts`,
    );
    setAssignments(data.items);
  }

  async function refreshAll() {
    setLoading(true);
    setError("");
    try {
      await Promise.all([loadAstronauts(), loadMissions()]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load data");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refreshAll();
  }, []);

  useEffect(() => {
    loadAssignments(selectedMission).catch((err) => {
      setError(err instanceof Error ? err.message : "Failed to load assignments");
    });
  }, [selectedMission]);

  async function createAstronaut(e: FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await api("/astronauts", {
        method: "POST",
        body: JSON.stringify(astronautForm),
      });
      setAstronautForm({ name: "", dob: "", birthplace: "", university_name: "" });
      await loadAstronauts();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create astronaut");
    }
  }

  async function removeAstronaut(name: string) {
    try {
      await api(`/astronauts/${encodeURIComponent(name)}`, { method: "DELETE" });
      await Promise.all([loadAstronauts(), selectedMission ? loadAssignments(selectedMission) : Promise.resolve()]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete astronaut");
    }
  }

  async function createMission(e: FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await api("/missions", {
        method: "POST",
        body: JSON.stringify({
          ...missionForm,
          ship_name: missionForm.ship_name || null,
          mission_start_date: missionForm.mission_start_date || null,
          mission_end_date: missionForm.mission_end_date || null,
        }),
      });
      setMissionForm({
        mission_name: "",
        ship_name: "",
        mission_start_date: "",
        mission_end_date: "",
      });
      await loadMissions();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create mission");
    }
  }

  async function removeMission(missionName: string) {
    try {
      await api(`/missions/${encodeURIComponent(missionName)}`, { method: "DELETE" });
      await loadMissions();
      if (selectedMission === missionName) {
        setSelectedMission("");
        setAssignments([]);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete mission");
    }
  }

  async function addAssignment(e: FormEvent) {
    e.preventDefault();
    if (!selectedMission || !assignmentAstronaut) return;
    try {
      await api(`/missions/${encodeURIComponent(selectedMission)}/astronauts`, {
        method: "POST",
        body: JSON.stringify({ astronaut_name: assignmentAstronaut }),
      });
      setAssignmentAstronaut("");
      await loadAssignments(selectedMission);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to assign astronaut");
    }
  }

  async function removeAssignment(missionName: string, astronautName: string) {
    try {
      await api(
        `/missions/${encodeURIComponent(missionName)}/astronauts/${encodeURIComponent(astronautName)}`,
        { method: "DELETE" },
      );
      await loadAssignments(missionName);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to remove assignment");
    }
  }

  return (
    <main className="page">
      <header className="header">
        <h1>Astronaut Mission Console</h1>
        <button onClick={refreshAll} disabled={loading}>
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </header>
      {error ? <p className="error">{error}</p> : null}

      <section className="grid">
        <article className="card">
          <h2>Astronauts</h2>
          <form onSubmit={createAstronaut} className="form">
            <input placeholder="Name" value={astronautForm.name} onChange={(e) => setAstronautForm((s) => ({ ...s, name: e.target.value }))} required />
            <input type="date" value={astronautForm.dob} onChange={(e) => setAstronautForm((s) => ({ ...s, dob: e.target.value }))} required />
            <input placeholder="Birthplace" value={astronautForm.birthplace} onChange={(e) => setAstronautForm((s) => ({ ...s, birthplace: e.target.value }))} required />
            <input placeholder="University" value={astronautForm.university_name} onChange={(e) => setAstronautForm((s) => ({ ...s, university_name: e.target.value }))} required />
            <button type="submit">Create Astronaut</button>
          </form>
          <ul className="list">
            {astronauts.map((astronaut) => (
              <li key={astronaut.name}>
                <div>
                  <strong>{astronaut.name}</strong>
                  <span>{astronaut.birthplace}</span>
                </div>
                <button onClick={() => removeAstronaut(astronaut.name)}>Delete</button>
              </li>
            ))}
          </ul>
        </article>

        <article className="card">
          <h2>Missions</h2>
          <form onSubmit={createMission} className="form">
            <input placeholder="Mission Name" value={missionForm.mission_name} onChange={(e) => setMissionForm((s) => ({ ...s, mission_name: e.target.value }))} required />
            <input placeholder="Ship Name" value={missionForm.ship_name ?? ""} onChange={(e) => setMissionForm((s) => ({ ...s, ship_name: e.target.value }))} />
            <input type="datetime-local" value={missionForm.mission_start_date ?? ""} onChange={(e) => setMissionForm((s) => ({ ...s, mission_start_date: e.target.value }))} />
            <input type="datetime-local" value={missionForm.mission_end_date ?? ""} onChange={(e) => setMissionForm((s) => ({ ...s, mission_end_date: e.target.value }))} />
            <button type="submit">Create Mission</button>
          </form>
          <ul className="list">
            {missions.map((mission) => (
              <li key={mission.mission_name}>
                <div>
                  <strong>{mission.mission_name}</strong>
                  <span>{mission.ship_name ?? "No ship specified"}</span>
                </div>
                <div className="actions">
                  <button onClick={() => setSelectedMission(mission.mission_name)}>Select</button>
                  <button onClick={() => removeMission(mission.mission_name)}>Delete</button>
                </div>
              </li>
            ))}
          </ul>
        </article>
      </section>

      <section className="card">
        <h2>Mission Crew Assignments</h2>
        <div className="inline-controls">
          <label>
            Mission
            <select value={selectedMission} onChange={(e) => setSelectedMission(e.target.value)}>
              <option value="">Select mission</option>
              {missions.map((mission) => (
                <option key={mission.mission_name} value={mission.mission_name}>
                  {mission.mission_name}
                </option>
              ))}
            </select>
          </label>
          <form onSubmit={addAssignment} className="inline-form">
            <select value={assignmentAstronaut} onChange={(e) => setAssignmentAstronaut(e.target.value)} required>
              <option value="">Select astronaut</option>
              {astronautOptions.map((name) => (
                <option key={name} value={name}>
                  {name}
                </option>
              ))}
            </select>
            <button type="submit" disabled={!selectedMission}>Assign</button>
          </form>
        </div>
        <ul className="list">
          {assignments.map((assignment) => (
            <li key={`${assignment.mission_name}:${assignment.astronaut_name}`}>
              <div>
                <strong>{assignment.astronaut_name}</strong>
                <span>{assignment.ship_name ?? "No ship"}</span>
              </div>
              <button onClick={() => removeAssignment(assignment.mission_name, assignment.astronaut_name)}>
                Remove
              </button>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}

export default App;
