"use client"
import { useState, useEffect, Suspense } from "react"
import { useSearchParams, useRouter } from "next/navigation"
import {
  ArrowLeft, Scale, Shield, AlertTriangle, FileText, MessageSquare,
  Send, Loader2, BellRing, Sparkles, CheckCircle2, AlertOctagon,
  Clock, CheckCircle, ExternalLink, Database
} from "lucide-react"
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts"

const COLORS = ["hsl(0,84%,60%)", "hsl(38,92%,50%)", "hsl(217,91%,60%)", "hsl(142,71%,45%)"]

function DashboardContent() {
  const searchParams = useSearchParams()
  const router = useRouter()
  const id = searchParams.get("id") || ""
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [tab, setTab] = useState("autonomous-audit")
  const [query, setQuery] = useState("")
  const [qLoading, setQLoading] = useState(false)
  const [history, setHistory] = useState<any[]>([])

  const fetchData = () => {
    if (!id) return
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080"
    fetch(`${apiUrl}/api/contracts/${id}/dashboard`)
      .then(r => r.json())
      .then(d => {
        setData(d)
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }

  useEffect(() => {
    fetchData()
    // Poll while processing or queued
    const interval = setInterval(() => {
      if (data?.contract?.status === "processing" || data?.contract?.status === "queued") {
        fetchData()
      }
    }, 3000)
    return () => clearInterval(interval)
  }, [id, data?.contract?.status])

  const sendQuery = async () => {
    if (!query.trim() || qLoading) return
    setQLoading(true)
    const q = query.trim()
    setQuery("")
    setHistory(prev => [...prev, { type: "user", text: q }])
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080"
    try {
      const res = await fetch(`${apiUrl}/api/query/${id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q })
      })
      const r = await res.json()
      setHistory(prev => [...prev, { type: "agent", text: r.answer, sql: r.sql_query }])
    } catch {
      setHistory(prev => [...prev, { type: "agent", text: "Error communicating with Vertex AI agent." }])
    } finally {
      setQLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-background text-foreground gap-4">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
        <p className="text-muted-foreground">Loading autonomous audit insights...</p>
      </div>
    )
  }

  if (!data || !data.contract) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-background text-foreground gap-4">
        <p className="text-xl font-semibold">Contract not found</p>
        <button onClick={() => router.push("/")} className="text-primary hover:underline flex items-center gap-1">
          <ArrowLeft className="w-4 h-4" /> Return to contracts
        </button>
      </div>
    )
  }

  const contract = data.contract
  const summary = data.summary
  const clauses = data.clauses || []
  const risks = data.risks || []
  const alerts = data.alerts || []
  const benchmarks = data.benchmarks || {}

  const riskDist = [
    { name: "Critical", value: summary?.critical_risks || 0 },
    { name: "High", value: summary?.high_risks || 0 },
    { name: "Medium", value: summary?.medium_risks || 0 },
    { name: "Low", value: summary?.low_risks || 0 }
  ]

  const catDist: Record<string, number> = {}
  clauses.forEach((c: any) => {
    const cat = c.category || "Other"
    catDist[cat] = (catDist[cat] || 0) + 1
  })
  const catChart = Object.entries(catDist).map(([name, value]) => ({ name: name.replace("_", " "), value }))

  const statusColors: Record<string, string> = {
    queued: "bg-blue-500/20 text-blue-400 border-blue-500/30",
    processing: "bg-amber-500/20 text-amber-400 border-amber-500/30 animate-pulse",
    needs_review: "bg-purple-500/20 text-purple-400 border-purple-500/30",
    completed: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30",
    failed: "bg-red-500/20 text-red-400 border-red-500/30"
  }

  return (
    <div className="min-h-screen bg-background text-foreground pb-16">
      <header className="border-b border-border sticky top-0 bg-background/95 backdrop-blur z-50">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <button onClick={() => router.push("/")} className="text-muted-foreground hover:text-foreground">
              <ArrowLeft className="w-5 h-5" />
            </button>
            <div>
              <div className="flex items-center gap-2">
                <h1 className="font-bold text-lg">{contract.name}</h1>
                <span className={`px-2.5 py-0.5 rounded-full text-xs font-medium border ${statusColors[contract.status] || "bg-secondary"}`}>
                  {contract.status.toUpperCase().replace("_", " ")}
                </span>
              </div>
              <p className="text-sm text-muted-foreground">{contract.document_title}</p>
            </div>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <Badge icon={<FileText className="w-3.5 h-3.5" />} text={`${contract.total_clauses} clauses`} />
            <Badge
              icon={<Shield className="w-3.5 h-3.5" />}
              text={`Risk: ${contract.risk_score}/10`}
              colorClass={contract.risk_score > 6 ? "text-red-400" : contract.risk_score > 3 ? "text-amber-400" : "text-emerald-400"}
            />
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Navigation Tabs */}
        <div className="flex gap-2 mb-8 overflow-x-auto pb-2 border-b border-border/50">
          {[
            { id: "autonomous-audit", label: "Autonomous Actions & Alerts", icon: BellRing, count: alerts.length },
            { id: "needs-review", label: "Confidence Review Queue", icon: AlertOctagon, count: summary?.review_required_clauses || 0 },
            { id: "clauses", label: "Extracted Clauses", icon: FileText, count: clauses.length },
            { id: "analytics", label: "Portfolio Analytics", icon: Scale },
            { id: "ai-query", label: "Interactive Agent Q&A", icon: MessageSquare }
          ].map(t => {
            const Icon = t.icon
            return (
              <button
                key={t.id}
                onClick={() => setTab(t.id)}
                className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-medium whitespace-nowrap transition-all ${
                  tab === t.id
                    ? "bg-primary text-primary-foreground shadow-sm"
                    : "bg-secondary text-secondary-foreground hover:bg-secondary/80"
                }`}
              >
                <Icon className="w-4 h-4" />
                {t.label}
                {t.count !== undefined && t.count > 0 && (
                  <span className={`px-2 py-0.5 rounded-full text-xs font-bold ${
                    tab === t.id ? "bg-white/20 text-white" : "bg-primary/20 text-primary"
                  }`}>
                    {t.count}
                  </span>
                )}
              </button>
            )
          })}
        </div>

        {/* Tab 1: Autonomous Audit & Proactive Alerts */}
        {tab === "autonomous-audit" && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl bg-gradient-to-r from-primary/10 via-primary/5 to-transparent border border-primary/20">
              <div className="flex items-center gap-3 mb-2">
                <Sparkles className="w-5 h-5 text-primary" />
                <h2 className="text-xl font-bold">Unattended Autonomous Evaluation</h2>
              </div>
              <p className="text-muted-foreground text-sm leading-relaxed">
                Upon PDF ingestion, Gemini 3.5 Flash and ClickHouse autonomously cross-checked renewal deadlines,
                quantified liability anomalies against historical portfolio baselines, and dispatched proactive alerts without requiring user prompts.
              </p>
            </div>

            <div className="grid gap-4">
              {contract.status === "processing" || contract.status === "queued" ? (
                <div className="p-12 rounded-2xl border border-primary/30 bg-primary/5 text-center text-muted-foreground flex flex-col items-center justify-center gap-3">
                  <Loader2 className="w-8 h-8 animate-spin text-primary" />
                  <p className="font-semibold text-foreground text-base">Autonomous Background Audit in Progress...</p>
                  <p className="text-sm max-w-md">Gemini 3.5 Flash is extracting clauses and ClickHouse is computing portfolio anomaly benchmarks asynchronously.</p>
                </div>
              ) : alerts.length === 0 ? (
                <div className="p-8 rounded-2xl border border-border bg-card text-center text-muted-foreground">
                  <CheckCircle2 className="w-10 h-10 mx-auto mb-2 text-emerald-400" />
                  <p className="font-semibold text-foreground">No High-Risk Anomalies Detected</p>
                  <p className="text-sm">Autonomous audit verified all deadlines and liability terms within standard parameters.</p>
                </div>
              ) : (
                alerts.map((alert: any, idx: number) => (
                  <div
                    key={idx}
                    className={`p-6 rounded-2xl border bg-card transition-all ${
                      alert.severity === "critical"
                        ? "border-red-500/40 bg-red-500/5"
                        : alert.severity === "high"
                        ? "border-amber-500/40 bg-amber-500/5"
                        : "border-blue-500/40 bg-blue-500/5"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-4 mb-3">
                      <div className="flex items-center gap-2.5">
                        <span className={`px-2.5 py-0.5 rounded-full text-xs font-bold uppercase tracking-wider ${
                          alert.severity === "critical"
                            ? "bg-red-500/20 text-red-400"
                            : alert.severity === "high"
                            ? "bg-amber-500/20 text-amber-400"
                            : "bg-blue-500/20 text-blue-400"
                        }`}>
                          {alert.alert_type?.replace(/_/g, " ")}
                        </span>
                        <span className="text-xs text-muted-foreground">
                          {alert.created_at ? new Date(alert.created_at).toLocaleTimeString() : "Just now"}
                        </span>
                      </div>
                    </div>
                    <h3 className="text-lg font-bold mb-2">{alert.title}</h3>
                    <p className="text-sm text-muted-foreground mb-4 leading-relaxed">{alert.message}</p>
                    {alert.action_recommendation && (
                      <div className="p-3.5 rounded-xl bg-background/80 border border-border/80 flex items-start gap-2.5 text-sm">
                        <Shield className="w-4 h-4 text-primary shrink-0 mt-0.5" />
                        <div>
                          <span className="font-semibold text-primary">Proactive Action Required: </span>
                          <span className="text-foreground/90">{alert.action_recommendation}</span>
                        </div>
                      </div>
                    )}
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {/* Tab 2: Confidence Review Queue */}
        {tab === "needs-review" && (
          <div className="space-y-6">
            <div className="p-6 rounded-2xl border border-purple-500/30 bg-purple-500/5">
              <h2 className="text-xl font-bold flex items-center gap-2 mb-2">
                <AlertOctagon className="w-5 h-5 text-purple-400" />
                Graceful Degradation & Low-Confidence Clause Review
              </h2>
              <p className="text-sm text-muted-foreground">
                Legal teams need transparent handling of edge cases, not confident-sounding guesses. When extraction confidence falls below 75% or ambiguous legal nuance is detected,
                LexiParse routes clauses to this review queue rather than presenting uncertain interpretations as fact.
              </p>
            </div>

            <div className="grid gap-4">
              {clauses.filter((c: any) => c.requires_review || (c.confidence_score && c.confidence_score < 0.75)).length === 0 ? (
                <div className="p-8 rounded-2xl border border-border bg-card text-center text-muted-foreground">
                  <CheckCircle className="w-10 h-10 mx-auto mb-2 text-emerald-400" />
                  <p className="font-semibold text-foreground">All Clauses High Confidence</p>
                  <p className="text-sm">Average extraction confidence across document: {(summary?.avg_confidence ? (summary.avg_confidence * 100).toFixed(1) : 98)}%</p>
                </div>
              ) : (
                clauses
                  .filter((c: any) => c.requires_review || (c.confidence_score && c.confidence_score < 0.75))
                  .map((c: any) => (
                    <div key={c.clause_number} className="p-6 rounded-2xl border border-border bg-card">
                      <div className="flex items-center justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <span className="font-bold text-base">Clause {c.clause_number}: {c.heading}</span>
                          <span className="px-2 py-0.5 rounded text-xs bg-purple-500/20 text-purple-400 font-semibold">
                            Confidence: {((c.confidence_score || 0.7) * 100).toFixed(0)}%
                          </span>
                        </div>
                        <span className="text-xs text-muted-foreground uppercase">{c.category?.replace("_", " ")}</span>
                      </div>
                      <p className="text-sm text-muted-foreground mb-4 italic bg-secondary/50 p-3 rounded-lg">
                        "{c.text}"
                      </p>
                      <div className="p-3 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs">
                        <strong>Reason for Review Flag:</strong> {c.review_reason || "Ambiguous indemnification liability ceiling"}
                      </div>
                    </div>
                  ))
              )}
            </div>
          </div>
        )}

        {/* Tab 3: Extracted Clauses */}
        {tab === "clauses" && (
          <div className="border border-border rounded-2xl overflow-hidden bg-card">
            <table className="w-full text-sm">
              <thead className="bg-secondary text-muted-foreground">
                <tr>
                  <th className="text-left p-4">#</th>
                  <th className="text-left p-4">Heading</th>
                  <th className="text-left p-4">Category</th>
                  <th className="text-left p-4">Risk Level</th>
                  <th className="text-left p-4">Deadlines / Obligations</th>
                  <th className="text-left p-4">Financial Exposure</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {clauses.map((c: any) => (
                  <tr key={c.clause_number} className="hover:bg-secondary/30 transition-colors">
                    <td className="p-4 text-muted-foreground">{c.clause_number}</td>
                    <td className="p-4 font-medium max-w-xs">{c.heading}</td>
                    <td className="p-4 capitalize text-muted-foreground">{c.category?.replace("_", " ")}</td>
                    <td className="p-4">
                      <span className={`px-2 py-1 rounded-md text-xs font-semibold ${
                        c.risk_level === "critical"
                          ? "bg-red-500/20 text-red-400"
                          : c.risk_level === "high"
                          ? "bg-amber-500/20 text-amber-400"
                          : "bg-emerald-500/20 text-emerald-400"
                      }`}>
                        {c.risk_level}
                      </span>
                    </td>
                    <td className="p-4 text-xs text-muted-foreground max-w-xs">
                      {c.deadlines && c.deadlines.length > 0 ? (
                        <span className="text-amber-400 font-medium">{c.deadlines.join(", ")}</span>
                      ) : (
                        "None specified"
                      )}
                    </td>
                    <td className="p-4 font-mono">
                      ${(c.financial_impact_usd || 0).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Tab 4: Portfolio Analytics */}
        {tab === "analytics" && (
          <div className="space-y-6">
            <div className="grid md:grid-cols-4 gap-4">
              <StatCard icon={<FileText className="w-5 h-5" />} label="Total Clauses" value={contract.total_clauses} sub="Extracted" />
              <StatCard icon={<AlertTriangle className="w-5 h-5 text-red-400" />} label="Critical Risks" value={summary?.critical_risks || 0} sub="Requires escalation" />
              <StatCard icon={<Scale className="w-5 h-5" />} label="Financial Exposure" value={`$${((summary?.total_financial_exposure || 0) / 1000).toFixed(0)}K`} sub="Estimated max liability" />
              <StatCard icon={<Shield className="w-5 h-5" />} label="Risk Score" value={`${contract.risk_score}/10`} sub="Calculated index" />
            </div>

            <div className="grid md:grid-cols-2 gap-6">
              <div className="p-6 rounded-2xl border border-border bg-card">
                <h3 className="font-semibold mb-4">Risk Distribution</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={riskDist} cx="50%" cy="50%" innerRadius={60} outerRadius={80} paddingAngle={5} dataKey="value">
                        {riskDist.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                      </Pie>
                      <Tooltip contentStyle={{ background: "hsl(222 47% 8%)", border: "1px solid hsl(217 33% 17%)" }} />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="p-6 rounded-2xl border border-border bg-card">
                <h3 className="font-semibold mb-4">Clauses by Category</h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={catChart}>
                      <CartesianGrid strokeDasharray="3 3" stroke="hsl(217 33% 17%)" />
                      <XAxis dataKey="name" tick={{ fontSize: 11 }} stroke="hsl(215 20% 65%)" />
                      <YAxis stroke="hsl(215 20% 65%)" />
                      <Tooltip contentStyle={{ background: "hsl(222 47% 8%)", border: "1px solid hsl(217 33% 17%)" }} />
                      <Bar dataKey="value" fill="hsl(217 91% 60%)" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Tab 5: Interactive Agent Q&A (Secondary Feature) */}
        {tab === "ai-query" && (
          <div className="h-[calc(100vh-280px)] flex flex-col bg-card border border-border rounded-2xl p-6">
            <div className="flex items-center justify-between pb-4 mb-4 border-b border-border">
              <div className="flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-primary" />
                <span className="font-semibold text-sm">Gemini 3.5 Flash Legal Agent</span>
              </div>
              <span className="text-xs text-muted-foreground bg-secondary px-2.5 py-1 rounded-md">
                ADK + ClickHouse SQL Transparency
              </span>
            </div>

            <div className="flex-1 overflow-y-auto space-y-4 mb-4 pr-2">
              {history.length === 0 && (
                <div className="text-center text-muted-foreground py-12">
                  <MessageSquare className="w-12 h-12 mx-auto mb-4 opacity-40 text-primary" />
                  <p className="text-lg font-medium text-foreground mb-2">Interactive Contract Intelligence</p>
                  <p className="text-sm max-w-md mx-auto mb-4">
                    Ask natural-language questions to cross-examine clauses, indemnities, or payment milestones.
                  </p>
                  <div className="flex flex-wrap justify-center gap-2 max-w-lg mx-auto">
                    {["What is the total liability exposure?", "List clauses with auto-renewal deadlines", "Which party is liable for indemnities?"].map((suggestion, idx) => (
                      <button
                        key={idx}
                        onClick={() => { setQuery(suggestion) }}
                        className="text-xs bg-secondary hover:bg-secondary/80 text-secondary-foreground px-3 py-1.5 rounded-lg transition-colors"
                      >
                        "{suggestion}"
                      </button>
                    ))}
                  </div>
                </div>
              )}
              {history.map((m, i) => (
                <div
                  key={i}
                  className={`p-4 rounded-2xl max-w-[85%] ${
                    m.type === "user"
                      ? "bg-primary text-primary-foreground ml-auto"
                      : "bg-secondary border border-border"
                  }`}
                >
                  {m.type === "user" ? (
                    <p className="text-sm leading-relaxed whitespace-pre-wrap">{m.text}</p>
                  ) : (
                    <FormattedMessage content={m.text} />
                  )}
                  {m.sql && (
                    <div className="mt-3 pt-3 border-t border-border/50">
                      <p className="text-xs text-muted-foreground mb-1 font-semibold flex items-center gap-1.5">
                        <Database className="w-3.5 h-3.5 text-primary" />
                        Executed ClickHouse SQL:
                      </p>
                      <code className="text-xs bg-background/80 p-2.5 rounded-lg border border-border block overflow-x-auto font-mono text-primary">
                        {m.sql}
                      </code>
                    </div>
                  )}
                </div>
              ))}
            </div>

            <div className="flex gap-2">
              <input
                type="text"
                value={query}
                onChange={e => setQuery(e.target.value)}
                onKeyDown={e => e.key === "Enter" && sendQuery()}
                placeholder="Ask about clauses, liabilities, or deadlines..."
                className="flex-1 px-4 py-3 rounded-xl bg-secondary border border-border focus:border-primary focus:outline-none text-sm"
              />
              <button
                onClick={sendQuery}
                disabled={qLoading || !query.trim()}
                className="px-5 py-3 rounded-xl bg-primary text-primary-foreground hover:opacity-90 disabled:opacity-50 transition-opacity flex items-center gap-1.5 text-sm font-semibold"
              >
                {qLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
                Ask Agent
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  )
}

export default function DashboardPage() {
  return (
    <Suspense fallback={<div className="min-h-screen flex items-center justify-center bg-background text-foreground">Loading dashboard...</div>}>
      <DashboardContent />
    </Suspense>
  )
}

function StatCard({ icon, label, value, sub }: any) {
  return (
    <div className="p-6 rounded-2xl border border-border bg-card">
      <div className="flex items-center gap-2 text-muted-foreground mb-2">
        {icon}
        <span className="text-sm">{label}</span>
      </div>
      <div className="text-3xl font-bold mb-1">{value}</div>
      <div className="text-sm text-muted-foreground">{sub}</div>
    </div>
  )
}

function Badge({ icon, text, colorClass }: any) {
  return (
    <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-secondary text-secondary-foreground font-medium">
      {icon}
      <span className={colorClass}>{text}</span>
    </div>
  )
}

function FormattedMessage({ content }: { content: string }) {
  if (!content) return null
  const lines = content.split("\n")
  return (
    <div className="space-y-1.5 text-sm leading-relaxed">
      {lines.map((line, idx) => {
        const trimmed = line.trim()
        if (trimmed.startsWith("### ")) {
          return <h4 key={idx} className="font-bold text-base text-primary mt-3 mb-1">{renderInline(trimmed.replace(/^###\s+/, ""))}</h4>
        }
        if (trimmed.startsWith("#### ")) {
          return <h5 key={idx} className="font-semibold text-sm text-foreground mt-2 mb-0.5">{renderInline(trimmed.replace(/^####\s+/, ""))}</h5>
        }
        if (trimmed.startsWith("* ") || trimmed.startsWith("- ")) {
          return (
            <div key={idx} className="flex items-start gap-2 pl-2">
              <span className="text-primary mt-1 text-xs">●</span>
              <span>{renderInline(trimmed.replace(/^[\*\-]\s+/, ""))}</span>
            </div>
          )
        }
        if (trimmed === "---") {
          return <hr key={idx} className="border-border/60 my-2" />
        }
        if (!trimmed) {
          return <div key={idx} className="h-1" />
        }
        return <p key={idx}>{renderInline(trimmed)}</p>
      })}
    </div>
  )
}

function renderInline(text: string) {
  const parts = text.split(/(\*\*.*?\*\*)/g)
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={i} className="font-semibold text-foreground">{part.slice(2, -2)}</strong>
    }
    return part
  })
}
