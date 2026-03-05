import { useState, useEffect, useCallback } from "react";
import {
  LineChart, Line, BarChart, Bar, PieChart, Pie, Cell,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend, Area, AreaChart
} from "recharts";
import {
  COLORS, ENERGY_COLORS, ENERGY_LABELS, ENERGY_ICONS, RATING_COLORS, MONTHS
} from "./styles/stylesheet";

const API_BASE = "http://localhost:8000/api";

const style = {
  app: {
    minHeight: "100vh",
    background: `linear-gradient(135deg, ${COLORS.bg} 0%, #EEF5F1 100%)`,
    fontFamily: "'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif",
    color: COLORS.text,
  },
  header: {
    background: COLORS.primary,
    color: "white",
    padding: "20px 32px",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    boxShadow: "0 2px 12px rgba(15,76,58,0.15)",
  },
  logo: { display: "flex", alignItems: "center", gap: 12 },
  logoIcon: {
    width: 36, height: 36, borderRadius: 10, background: COLORS.accent,
    display: "flex", alignItems: "center", justifyContent: "center", fontSize: 20,
  },
  logoText: { fontSize: 22, fontWeight: 700, letterSpacing: "-0.5px" },
  logoSub: { fontSize: 12, opacity: 0.7, fontWeight: 400 },
  nav: { display: "flex", gap: 4 },
  navBtn: (active) => ({
    padding: "8px 18px", borderRadius: 8, border: "none",
    background: active ? "rgba(255,255,255,0.15)" : "transparent",
    color: "white", cursor: "pointer", fontSize: 14,
    fontWeight: active ? 600 : 400, transition: "all 0.2s",
  }),
  main: { maxWidth: 1200, margin: "0 auto", padding: "24px 24px 48px" },
  buildingSelector: { display: "flex", gap: 12, marginBottom: 24, flexWrap: "wrap" },
  buildingChip: (active) => ({
    padding: "10px 20px", borderRadius: 12,
    border: `2px solid ${active ? COLORS.primary : COLORS.border}`,
    background: active ? COLORS.primary : COLORS.card,
    color: active ? "white" : COLORS.text,
    cursor: "pointer", fontSize: 14, fontWeight: 500, transition: "all 0.2s",
    boxShadow: active ? "0 2px 8px rgba(15,76,58,0.2)" : "none",
  }),
  statsGrid: {
    display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: 16, marginBottom: 24,
  },
  statCard: {
    background: COLORS.card, borderRadius: 16, padding: "20px 24px",
    boxShadow: "0 1px 4px rgba(0,0,0,0.04)", border: `1px solid ${COLORS.border}`,
  },
  statLabel: { fontSize: 13, color: COLORS.textSecondary, marginBottom: 6, fontWeight: 500 },
  statValue: { fontSize: 28, fontWeight: 700, color: COLORS.text, lineHeight: 1.2 },
  statUnit: { fontSize: 14, fontWeight: 400, color: COLORS.textSecondary, marginLeft: 4 },
  statChange: (positive) => ({
    display: "inline-flex", alignItems: "center", gap: 4,
    fontSize: 13, fontWeight: 600,
    color: positive ? COLORS.accent : COLORS.danger,
    marginTop: 8, padding: "2px 8px", borderRadius: 6,
    background: positive ? "#F0FDF4" : "#FEF2F2",
  }),
  chartsGrid: {
    display: "grid", gridTemplateColumns: "2fr 1fr", gap: 20, marginBottom: 24,
  },
  chartCard: {
    background: COLORS.card, borderRadius: 16, padding: 24,
    boxShadow: "0 1px 4px rgba(0,0,0,0.04)", border: `1px solid ${COLORS.border}`,
  },
  chartTitle: { fontSize: 16, fontWeight: 600, marginBottom: 20, color: COLORS.text },
  ratingBadge: (rating) => ({
    display: "inline-flex", alignItems: "center", justifyContent: "center",
    width: 48, height: 48, borderRadius: 12,
    background: RATING_COLORS[rating] || "#999",
    color: "white", fontSize: 20, fontWeight: 700,
  }),
  formOverlay: {
    position: "fixed", inset: 0, background: "rgba(0,0,0,0.4)",
    display: "flex", alignItems: "center", justifyContent: "center", zIndex: 1000,
  },
  formCard: {
    background: COLORS.card, borderRadius: 20, padding: 32,
    width: "100%", maxWidth: 480, boxShadow: "0 20px 60px rgba(0,0,0,0.15)",
  },
  formTitle: { fontSize: 20, fontWeight: 700, marginBottom: 24, color: COLORS.text },
  formGroup: { marginBottom: 16 },
  formLabel: {
    display: "block", fontSize: 13, fontWeight: 500,
    color: COLORS.textSecondary, marginBottom: 6,
  },
  formInput: {
    width: "100%", padding: "10px 14px", borderRadius: 10,
    border: `1.5px solid ${COLORS.border}`, fontSize: 14, outline: "none",
    boxSizing: "border-box", fontFamily: "inherit",
  },
  formSelect: {
    width: "100%", padding: "10px 14px", borderRadius: 10,
    border: `1.5px solid ${COLORS.border}`, fontSize: 14, outline: "none",
    background: "white", boxSizing: "border-box", fontFamily: "inherit",
  },
  btnPrimary: {
    padding: "12px 24px", borderRadius: 10, border: "none",
    background: COLORS.primary, color: "white", fontSize: 14,
    fontWeight: 600, cursor: "pointer", width: "100%",
  },
  btnSecondary: {
    padding: "12px 24px", borderRadius: 10,
    border: `1.5px solid ${COLORS.border}`, background: "transparent",
    color: COLORS.text, fontSize: 14, fontWeight: 500, cursor: "pointer", width: "100%",
  },
  btnAdd: {
    padding: "10px 20px", borderRadius: 10, border: "none",
    background: COLORS.accent, color: "white", fontSize: 14,
    fontWeight: 600, cursor: "pointer", display: "flex", alignItems: "center", gap: 6,
  },
  table: { width: "100%", borderCollapse: "separate", borderSpacing: "0 4px" },
  th: {
    textAlign: "left", padding: "8px 16px", fontSize: 12, fontWeight: 600,
    color: COLORS.textSecondary, textTransform: "uppercase", letterSpacing: "0.5px",
  },
  td: { padding: "12px 16px", fontSize: 14, background: COLORS.bg, borderTop: "none" },
  tdFirst: { borderRadius: "8px 0 0 8px" },
  tdLast: { borderRadius: "0 8px 8px 0" },
  energyBadge: (type) => ({
    display: "inline-flex", alignItems: "center", gap: 6,
    padding: "4px 10px", borderRadius: 6, fontSize: 13, fontWeight: 500,
    background: `${ENERGY_COLORS[type]}15`, color: ENERGY_COLORS[type],
  }),
  emptyState: { textAlign: "center", padding: "48px 24px", color: COLORS.textSecondary },
};

function Spinner() {
  return (
    <div style={{ display: "flex", justifyContent: "center", padding: 48 }}>
      <div style={{
        width: 40, height: 40, borderRadius: "50%",
        border: `3px solid ${COLORS.border}`, borderTopColor: COLORS.primary,
        animation: "spin 0.8s linear infinite",
      }} />
      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  );
}

function StatCard({ label, value, unit, change, icon }) {
  return (
    <div style={style.statCard}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <div style={style.statLabel}>{label}</div>
          <div style={style.statValue}>
            {typeof value === "number" ? value.toLocaleString("de-DE", { maximumFractionDigits: 1 }) : value}
            <span style={style.statUnit}>{unit}</span>
          </div>
          {change !== undefined && change !== 0 && (
            <div style={style.statChange(change < 0)}>
              {change < 0 ? "↓" : "↑"} {Math.abs(change).toFixed(1)}%
              <span style={{ fontWeight: 400, marginLeft: 4 }}>vs last month</span>
            </div>
          )}
        </div>
        <span style={{ fontSize: 28, opacity: 0.6 }}>{icon}</span>
      </div>
    </div>
  );
}

function AddReadingModal({ building, onClose, onSave }) {
  const [form, setForm] = useState({
    energy_type: "electricity", value: "", unit: "kwh",
    date: new Date().toISOString().split("T")[0], notes: "",
  });
  const [saving, setSaving] = useState(false);

  const handleSubmit = async () => {
    if (!form.value) return;
    setSaving(true);
    try {
      const result = await fetch(`${API_BASE}/readings/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ building: building.id, ...form, value: parseFloat(form.value) }),
      });
      if (result.ok) { onSave(); onClose(); }
    } catch (err) { console.error("Failed to save:", err); }
    setSaving(false);
  };

  return (
    <div style={style.formOverlay} onClick={onClose}>
      <div style={style.formCard} onClick={(e) => e.stopPropagation()}>
        <div style={style.formTitle}>Add Energy Reading</div>
        <div style={{ fontSize: 13, color: COLORS.textSecondary, marginBottom: 20 }}>
          Recording for: <strong>{building.name}</strong>
        </div>
        <div style={style.formGroup}>
          <label style={style.formLabel}>Energy Type</label>
          <select style={style.formSelect} value={form.energy_type}
            onChange={(e) => setForm({ ...form, energy_type: e.target.value })}>
            <option value="electricity">⚡ Electricity</option>
            <option value="natural_gas">🔥 Natural Gas</option>
            <option value="heating_oil">🛢️ Heating Oil</option>
            <option value="district_heating">🏭 District Heating</option>
            <option value="water">💧 Water</option>
            <option value="solar_generated">☀️ Solar Generated</option>
          </select>
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr", gap: 12 }}>
          <div style={style.formGroup}>
            <label style={style.formLabel}>Value</label>
            <input style={style.formInput} type="number" step="0.1" placeholder="e.g. 250"
              value={form.value} onChange={(e) => setForm({ ...form, value: e.target.value })} />
          </div>
          <div style={style.formGroup}>
            <label style={style.formLabel}>Unit</label>
            <select style={style.formSelect} value={form.unit}
              onChange={(e) => setForm({ ...form, unit: e.target.value })}>
              <option value="kwh">kWh</option>
              <option value="m3">m³</option>
              <option value="liters">Liters</option>
            </select>
          </div>
        </div>
        <div style={style.formGroup}>
          <label style={style.formLabel}>Date</label>
          <input style={style.formInput} type="date" value={form.date}
            onChange={(e) => setForm({ ...form, date: e.target.value })} />
        </div>
        <div style={style.formGroup}>
          <label style={style.formLabel}>Notes (optional)</label>
          <input style={style.formInput} type="text" placeholder="e.g. Meter reading #4521"
            value={form.notes} onChange={(e) => setForm({ ...form, notes: e.target.value })} />
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginTop: 8 }}>
          <button style={style.btnSecondary} onClick={onClose}>Cancel</button>
          <button style={{ ...style.btnPrimary, opacity: saving ? 0.6 : 1 }}
            onClick={handleSubmit} disabled={saving}>
            {saving ? "Saving..." : "Save Reading"}
          </button>
        </div>
      </div>
    </div>
  );
}

function CustomTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div style={{
      background: "white", padding: "12px 16px", borderRadius: 12,
      boxShadow: "0 4px 20px rgba(0,0,0,0.12)", border: `1px solid ${COLORS.border}`,
    }}>
      <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 6 }}>{label}</div>
      {payload.map((p, i) => (
        <div key={i} style={{ fontSize: 12, color: p.color, display: "flex", gap: 8, marginBottom: 2 }}>
          <span>{p.name}:</span>
          <strong>{typeof p.value === "number" ? p.value.toFixed(1) : p.value}</strong>
        </div>
      ))}
    </div>
  );
}

export default function App() {
  const [view, setView] = useState("dashboard");
  const [buildings, setBuildings] = useState([]);
  const [selectedBuilding, setSelectedBuilding] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [readings, setReadings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showAddModal, setShowAddModal] = useState(false);
  const [benchmarks, setBenchmarks] = useState(null);

  useEffect(() => {
    let mounted = true;
    async function loadBuildings() {
      try {
        const response = await fetch(`${API_BASE}/buildings/`);
        const data = await response.json();
        const buildingList = data.results || data;
        if (mounted) {
          setBuildings(buildingList);
          if (buildingList.length > 0) setSelectedBuilding(buildingList[0]);
          setLoading(false);
        }
      } catch (error) {
        console.error("Failed to fetch buildings:", error);
        if (mounted) setLoading(false);
      }
    }
    loadBuildings();
    return () => { mounted = false; };
  }, []);

  useEffect(() => {
    if (!selectedBuilding) return;
    let mounted = true;
    async function loadBuildingData() {
      try {
        const [dashboardResponse, readingsResponse, benchmarksResponse] = await Promise.all([
          fetch(`${API_BASE}/buildings/${selectedBuilding.id}/dashboard/`),
          fetch(`${API_BASE}/readings/?building=${selectedBuilding.id}`),
          fetch(`${API_BASE}/buildings/${selectedBuilding.id}/benchmarks/`),
        ]);
        if (mounted) {
          setDashboard(await dashboardResponse.json());
          const readingsData = await readingsResponse.json();
          setReadings(readingsData.results || readingsData);
          setBenchmarks(await benchmarksResponse.json());
        }
      } catch (error) { console.error("Failed to load building data:", error); }
    }
    loadBuildingData();
    return () => { mounted = false; };
  }, [selectedBuilding]);

  const refreshData = () => {
    if (!selectedBuilding) return;
    Promise.all([
      fetch(`${API_BASE}/buildings/${selectedBuilding.id}/dashboard/`).then(response => response.json()),
      fetch(`${API_BASE}/readings/?building=${selectedBuilding.id}`).then(response => response.json()),
    ]).then(([dashboardData, readingsData]) => {
      setDashboard(dashboardData);
      setReadings(readingsData.results || readingsData);
    }).catch(console.error);
  };

  const downloadReport = async () => {
    if (!selectedBuilding) return;
    try {
      const response = await fetch(`${API_BASE}/buildings/${selectedBuilding.id}/report/`);
      const pdfBlob = await response.blob();
      const downloadUrl = window.URL.createObjectURL(pdfBlob);
      const link = document.createElement("a");
      link.href = downloadUrl;
      link.download = `GreenHome_Report_${selectedBuilding.name.replace(/ /g, "_")}.pdf`;
      link.click();
      window.URL.revokeObjectURL(downloadUrl);
    } catch (error) { console.error("Failed to download report:", error); }
  };

  const monthlyTrends = (dashboard?.monthly_trends || [])
    .slice().sort((a, b) => a.year - b.year || a.month - b.month)
    .map((m) => ({
      name: `${MONTHS[m.month - 1]} ${String(m.year).slice(-2)}`,
      "CO₂ (kg)": Math.round(m.total_co2_kg),
      "Energy (kWh)": Math.round(m.total_kwh),
      electricity: Math.round(m.electricity_kwh),
      gas: Math.round(m.gas_kwh),
      heating: Math.round(m.heating_kwh),
    }));

  const co2ByType = Object.entries(dashboard?.co2_by_type || {}).map(([type, value]) => ({
    name: ENERGY_LABELS[type] || type,
    value: Math.round(value * 10) / 10,
    color: ENERGY_COLORS[type] || "#999",
  }));

  if (loading) return <div style={style.app}><Spinner /></div>;

  return (
    <div style={style.app}>
      <header style={style.header}>
        <div style={style.logo}>
          <div style={style.logoIcon}>🌱</div>
          <div>
            <div style={style.logoText}>GreenHome</div>
            <div style={style.logoSub}>Household Energy Tracker</div>
          </div>
        </div>
        <nav style={style.nav}>
          {["dashboard", "readings"].map((v) => (
            <button key={v} style={style.navBtn(view === v)} onClick={() => setView(v)}>
              {v === "dashboard" ? "📊 Dashboard" : "📋 Readings"}
            </button>
          ))}
        </nav>
      </header>

      <main style={style.main}>
        <div style={style.buildingSelector}>
          {buildings.map((b) => (
            <button key={b.id} style={style.buildingChip(selectedBuilding?.id === b.id)}
              onClick={() => setSelectedBuilding(b)}>
              {b.building_type === "house" ? "🏠" : "🏢"} {b.name}
            </button>
          ))}
          <button style={{
            padding: "10px 20px", borderRadius: 12, border: "none",
            background: COLORS.primary, color: "white", fontSize: 14,
            fontWeight: 600, cursor: "pointer", display: "flex",
            alignItems: "center", gap: 6, marginLeft: "auto",
          }} onClick={downloadReport}>
            📄 Download PDF Report
          </button>
        </div>

        {view === "dashboard" && dashboard && (
          <>
            <div style={style.statsGrid}>
              <StatCard label="Total CO₂ Emissions" value={dashboard.total_co2_kg} unit="kg" icon="🌍" />
              <StatCard label="Total Energy Used" value={dashboard.total_kwh} unit="kWh" icon="⚡" />
              <StatCard label="Monthly Change" value={Math.abs(dashboard.month_over_month_change)}
                unit="%" change={dashboard.month_over_month_change} icon="📈" />
              <div style={style.statCard}>
                <div style={style.statLabel}>Efficiency Rating</div>
                <div style={{ display: "flex", alignItems: "center", gap: 16, marginTop: 8 }}>
                  <div style={style.ratingBadge(dashboard.efficiency_rating)}>
                    {dashboard.efficiency_rating}
                  </div>
                  <div>
                    <div style={{ fontSize: 14, fontWeight: 600 }}>
                      {dashboard.avg_co2_per_sqm} kg CO₂/m²
                    </div>
                    <div style={{ fontSize: 12, color: COLORS.textSecondary }}>
                      per year · German EnEV scale
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div style={style.chartsGrid}>
              <div style={style.chartCard}>
                <div style={style.chartTitle}>Monthly CO₂ Emissions Trend</div>
                {monthlyTrends.length > 0 ? (
                  <ResponsiveContainer width="100%" height={280}>
                    <AreaChart data={monthlyTrends}>
                      <defs>
                        <linearGradient id="co2Gradient" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor={COLORS.primary} stopOpacity={0.15} />
                          <stop offset="95%" stopColor={COLORS.primary} stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke={COLORS.border} />
                      <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                      <YAxis tick={{ fontSize: 12 }} />
                      <Tooltip content={<CustomTooltip />} />
                      <Area type="monotone" dataKey="CO₂ (kg)" stroke={COLORS.primary}
                        strokeWidth={2.5} fill="url(#co2Gradient)" />
                    </AreaChart>
                  </ResponsiveContainer>
                ) : <div style={style.emptyState}>No data yet</div>}
              </div>

              <div style={style.chartCard}>
                <div style={style.chartTitle}>CO₂ by Energy Source</div>
                {co2ByType.length > 0 ? (
                  <ResponsiveContainer width="100%" height={280}>
                    <PieChart>
                      <Pie data={co2ByType} cx="50%" cy="50%" innerRadius={55}
                        outerRadius={90} paddingAngle={3} dataKey="value">
                        {co2ByType.map((entry, i) => (
                          <Cell key={i} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip content={<CustomTooltip />} />
                      <Legend formatter={(value) => (
                        <span style={{ fontSize: 12, color: COLORS.textSecondary }}>{value}</span>
                      )} />
                    </PieChart>
                  </ResponsiveContainer>
                ) : <div style={style.emptyState}>No data yet</div>}
              </div>
            </div>

            <div style={style.chartCard}>
              <div style={style.chartTitle}>Monthly Energy Breakdown</div>
              {monthlyTrends.length > 0 ? (
                <ResponsiveContainer width="100%" height={300}>
                  <BarChart data={monthlyTrends}>
                    <CartesianGrid strokeDasharray="3 3" stroke={COLORS.border} />
                    <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip content={<CustomTooltip />} />
                    <Legend />
                    <Bar dataKey="electricity" name="Electricity" fill={COLORS.electricity} radius={[4, 4, 0, 0]} />
                    <Bar dataKey="gas" name="Gas" fill={COLORS.gas} radius={[4, 4, 0, 0]} />
                    <Bar dataKey="heating" name="Heating" fill={COLORS.heating} radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : <div style={style.emptyState}>No data yet</div>}
            </div>
            {benchmarks && (
              <div style={{ ...style.chartCard, marginTop: 20 }}>
                <div style={style.chartTitle}>Comparison with German Household Averages</div>
                <div style={{ fontSize: 13, color: COLORS.textSecondary, marginBottom: 16 }}>
                  Based on BDEW, Heizspiegel Deutschland, and Umweltbundesamt 2024
                  for a {selectedBuilding?.num_residents}-person household
                  in {selectedBuilding?.area_sqm} m² {selectedBuilding?.building_type}.
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))", gap: 16 }}>
                  {[
                    {
                      label: "Electricity", icon: "⚡",
                      actual: Math.round((dashboard?.co2_by_type?.electricity || 0) / 0.380),
                      benchmark: benchmarks.annual.electricity_kwh,
                      unit: "kWh/yr",
                    },
                    {
                      label: "Heating", icon: "🔥",
                      actual: Math.round(
                        ((dashboard?.co2_by_type?.natural_gas || 0) / 0.201) +
                        ((dashboard?.co2_by_type?.district_heating || 0) / 0.120)
                      ),
                      benchmark: benchmarks.annual.heating_kwh,
                      unit: "kWh/yr",
                    },
                    {
                      label: "Total CO₂", icon: "🌍",
                      actual: Math.round(dashboard?.total_co2_kg || 0),
                      benchmark: benchmarks.annual.total_co2_kg,
                      unit: "kg/yr",
                    },
                  ].map((item, i) => {
                    const percentage = item.benchmark > 0
                      ? ((item.actual - item.benchmark) / item.benchmark * 100) : 0;
                    const isBelowAverage = percentage <= 0;
                    return (
                      <div key={i} style={{
                        padding: 16, borderRadius: 12, border: `1px solid ${COLORS.border}`,
                        background: isBelowAverage ? "#F0FDF4" : "#FEF2F2",
                      }}>
                        <div style={{ fontSize: 13, color: COLORS.textSecondary, marginBottom: 8 }}>
                          {item.icon} {item.label}
                        </div>
                        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                          <span style={{ fontSize: 12 }}>You</span>
                          <strong style={{ fontSize: 14 }}>{item.actual.toLocaleString("de-DE")} {item.unit}</strong>
                        </div>
                        <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8 }}>
                          <span style={{ fontSize: 12 }}>German avg</span>
                          <span style={{ fontSize: 14, color: COLORS.textSecondary }}>
                            {item.benchmark.toLocaleString("de-DE")} {item.unit}
                          </span>
                        </div>
                        <div style={{
                          height: 8, borderRadius: 4, background: COLORS.border, overflow: "hidden",
                        }}>
                          <div style={{
                            height: "100%", borderRadius: 4,
                            width: `${Math.min(100, (item.actual / item.benchmark) * 100)}%`,
                            background: isBelowAverage ? COLORS.accent : COLORS.danger,
                            transition: "width 0.5s",
                          }} />
                        </div>
                        <div style={{
                          fontSize: 12, fontWeight: 600, marginTop: 6,
                          color: isBelowAverage ? COLORS.accent : COLORS.danger,
                        }}>
                          {isBelowAverage ? "↓" : "↑"} {Math.abs(percentage).toFixed(0)}% {isBelowAverage ? "below" : "above"} average
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </>
        )}

        {view === "readings" && (
          <div style={style.chartCard}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
              <div style={style.chartTitle}>Energy Readings</div>
              <button style={style.btnAdd} onClick={() => setShowAddModal(true)}>+ Add Reading</button>
            </div>
            {readings.length > 0 ? (
              <div style={{ overflowX: "auto" }}>
                <table style={style.table}>
                  <thead>
                    <tr>
                      <th style={style.th}>Date</th>
                      <th style={style.th}>Type</th>
                      <th style={style.th}>Value</th>
                      <th style={style.th}>CO₂</th>
                      <th style={style.th}>Notes</th>
                    </tr>
                  </thead>
                  <tbody>
                    {readings.map((r) => (
                      <tr key={r.id}>
                        <td style={{ ...style.td, ...style.tdFirst, fontWeight: 500 }}>
                          {new Date(r.date).toLocaleDateString("de-DE")}
                        </td>
                        <td style={style.td}>
                          <span style={style.energyBadge(r.energy_type)}>
                            {ENERGY_ICONS[r.energy_type]} {ENERGY_LABELS[r.energy_type]}
                          </span>
                        </td>
                        <td style={style.td}>
                          <strong>{r.value.toLocaleString("de-DE")}</strong> {r.unit}
                        </td>
                        <td style={style.td}>
                          <span style={{ color: COLORS.primary, fontWeight: 600 }}>
                            {r.co2_kg?.toFixed(2)} kg
                          </span>
                        </td>
                        <td style={{ ...style.td, ...style.tdLast, color: COLORS.textSecondary }}>
                          {r.notes || "—"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <div style={style.emptyState}>
                <div style={{ fontSize: 48, marginBottom: 16 }}>📊</div>
                <div style={{ fontSize: 16, fontWeight: 600, marginBottom: 8 }}>No readings yet</div>
                <div style={{ fontSize: 14 }}>Start tracking by adding your first reading.</div>
              </div>
            )}
          </div>
        )}
      </main>

      {showAddModal && selectedBuilding && (
        <AddReadingModal building={selectedBuilding}
          onClose={() => setShowAddModal(false)} onSave={refreshData} />
      )}

      <footer style={{
        textAlign: "center", padding: "24px", color: COLORS.textSecondary,
        fontSize: 13, borderTop: `1px solid ${COLORS.border}`,
      }}>
        GreenHome v1.0 · Built with React + Django · CO₂ factors from{" "}
        <span style={{ color: COLORS.primary }}>Umweltbundesamt 2024</span>
      </footer>
    </div>
  );
}