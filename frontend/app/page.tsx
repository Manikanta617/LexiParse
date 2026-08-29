"use client"
import { useState, useEffect } from "react"
import { useRouter } from "next/navigation"
import {
  FileText, Upload, ChevronRight, Shield, Scale, AlertTriangle,
  Zap, BellRing, Sparkles, AlertOctagon, CheckCircle2, Clock
} from "lucide-react"

export default function LandingPage() {
  const router = useRouter()
  const [contracts, setContracts] = useState<any[]>([])
  const [alerts, setAlerts] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080"
    Promise.all([
      fetch(`${apiUrl}/api/contracts`).then(r => r.json()).catch(() => []),
      fetch(`${apiUrl}/api/contracts/alerts/feed`).then(r => r.json()).catch(() => [])
    ]).then(([cData, aData]) => {
      setContracts(cData || [])
      setAlerts(aData || [])
      setLoading(false)
    })
  }, [])

  const statusBadges: Record<string, { label: string, color: string }> = {
    queued: { label: "Queued", color: "bg-blue-500/20 text-blue-400 border-blue-500/30" },
    processing: { label: "Processing", color: "bg-amber-500/20 text-amber-400 border-amber-500/30 animate-pulse" },
    needs_review: { label: "Needs Review", color: "bg-purple-500/20 text-purple-400 border-purple-500/30" },
    completed: { label: "Completed", color: "bg-emerald-500/20 text-emerald-400 border-emerald-500/30" },
    failed: { label: "Failed", color: "bg-red-500/20 text-red-400 border-red-500/30" }
  }

  return (
    <div className="min-h-screen bg-background text-foreground pb-20">
      <header className="border-b border-border">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Scale className="w-6 h-6 text-primary" />
            <span className="font-bold text-lg tracking-tight">LexiParse</span>
            <span className="ml-2 text-xs font-semibold px-2 py-0.5 rounded-md bg-primary/10 text-primary border border-primary/20">
              Taskmaster Agent
            </span>
          </div>
          <div className="flex items-center gap-4 text-sm text-muted-foreground">
            <span className="hidden sm:inline">Autonomous Contract Auditor</span>
            <span className="px-2.5 py-1 rounded-full bg-secondary text-xs font-medium">Gemini 3.5 Flash</span>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        {/* Hero Section */}
        <div className="text-center max-w-3xl mx-auto mb-16">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-secondary text-xs font-medium text-muted-foreground mb-4">
            <Sparkles className="w-3.5 h-3.5 text-primary" /> Unattended Contract Workflow & Risk Auditing
          </div>
          <h1 className="text-4xl sm:text-5xl font-extrabold tracking-tight mb-6">
            Autonomous Contract Auditing.<br />
            <span className="text-primary">Takes Action While You Sleep.</span>
          </h1>
          <p className="text-lg text-muted-foreground mb-8 leading-relaxed">
            LexiParse transforms contract ingestion into an autonomous workflow. It monitors renewal windows,
            benchmarks liability caps against your portfolio, routes ambiguous clauses for human review, and proactively alerts you before deadlines pass.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <button
              onClick={() => router.push("/upload")}
              className="w-full sm:w-auto inline-flex items-center justify-center gap-2 bg-primary text-primary-foreground px-8 py-4 rounded-xl font-semibold text-lg hover:opacity-90 transition-opacity shadow-lg shadow-primary/20"
            >
              <Upload className="w-5 h-5" /> Ingest & Auto-Audit Contract <ChevronRight className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Proactive Live Alerts Banner */}
        {alerts.length > 0 && (
          <div className="mb-12 p-6 rounded-2xl border border-primary/30 bg-primary/5">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2.5">
                <BellRing className="w-5 h-5 text-primary animate-bounce" />
                <h3 className="font-bold text-base">Live Autonomous Action Feed</h3>
              </div>
              <span className="text-xs text-muted-foreground">Generated proactively across active contracts</span>
            </div>
            <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {alerts.slice(0, 3).map((a: any, i: number) => (
                <div key={i} className="p-4 rounded-xl border border-border/80 bg-card text-xs">
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="font-bold text-amber-400 uppercase tracking-wider text-[10px]">
                      {a.alert_type?.replace(/_/g, " ")}
                    </span>
                    <span className="text-muted-foreground">
                      {a.created_at ? new Date(a.created_at).toLocaleDateString() : "Recent"}
                    </span>
                  </div>
                  <p className="font-semibold text-foreground mb-1 line-clamp-1">{a.title}</p>
                  <p className="text-muted-foreground line-clamp-2 mb-2">{a.message}</p>
                  {a.action_recommendation && (
                    <p className="text-primary font-medium line-clamp-1">→ {a.action_recommendation}</p>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Feature Cards */}
        <div className="grid md:grid-cols-3 gap-6 mb-16">
          <FeatureCard
            icon={<Zap className="w-6 h-6" />}
            title="Unattended Autonomous Action"
            description="Background pipeline evaluates auto-renewal notice dates, compares indemnity exposure against portfolio medians, and emits proactive notifications."
          />
          <FeatureCard
            icon={<AlertOctagon className="w-6 h-6" />}
            title="Graceful Degradation & Review Queue"
            description="Ambiguous phrasing and low-confidence clauses (<75%) are automatically routed to a dedicated review state rather than asserted as fact."
          />
          <FeatureCard
            icon={<Scale className="w-6 h-6" />}
            title="SQL Transparency via ClickHouse"
            description="Every audit metric, financial exposure aggregate, and deadline index is backed by verifiable ClickHouse queries and Gemini 3.5 Flash analysis."
          />
        </div>

        {/* Contracts Portfolio */}
        <div className="border border-border rounded-2xl p-8 bg-card">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h2 className="text-2xl font-bold flex items-center gap-2">
                <FileText className="w-6 h-6 text-primary" /> Active Contract Portfolio
              </h2>
              <p className="text-xs text-muted-foreground mt-1">
                Monitored continuously for deadlines, liability shifts, and required reviews
              </p>
            </div>
            <button
              onClick={() => router.push("/upload")}
              className="text-sm font-semibold text-primary hover:underline"
            >
              + Ingest Contract
            </button>
          </div>

          {loading ? (
            <div className="text-center py-12 text-muted-foreground">Loading portfolio...</div>
          ) : contracts.length === 0 ? (
            <div className="text-center py-12 text-muted-foreground">
              <p className="mb-4">No contracts ingested yet.</p>
              <button onClick={() => router.push("/upload")} className="text-primary font-medium hover:underline">
                Upload your first contract for autonomous auditing →
              </button>
            </div>
          ) : (
            <div className="grid gap-3">
              {contracts.map((c: any) => {
                const badge = statusBadges[c.status] || { label: c.status, color: "bg-secondary" }
                return (
                  <div
                    key={c.id}
                    onClick={() => router.push(`/dashboard?id=${c.id}`)}
                    className="flex flex-col sm:flex-row sm:items-center justify-between p-4 rounded-xl border border-border hover:border-primary/50 cursor-pointer transition-all gap-4 bg-background/50 hover:bg-secondary/20"
                  >
                    <div>
                      <div className="flex items-center gap-2.5">
                        <h3 className="font-semibold text-base">{c.name}</h3>
                        <span className={`px-2 py-0.5 rounded text-[11px] font-semibold border ${badge.color}`}>
                          {badge.label}
                        </span>
                        {c.needs_review_count > 0 && (
                          <span className="px-2 py-0.5 rounded text-[11px] bg-purple-500/20 text-purple-300 font-semibold">
                            {c.needs_review_count} to review
                          </span>
                        )}
                      </div>
                      <p className="text-xs text-muted-foreground mt-0.5">{c.document_title}</p>
                    </div>
                    <div className="flex items-center gap-6 text-xs text-muted-foreground">
                      <span>{c.total_clauses} clauses</span>
                      <span className={`font-semibold ${c.risk_score > 6 ? "text-red-400" : c.risk_score > 3 ? "text-amber-400" : "text-emerald-400"}`}>
                        Risk: {c.risk_score}/10
                      </span>
                      <ChevronRight className="w-4 h-4 text-muted-foreground" />
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

function FeatureCard({ icon, title, description }: { icon: React.ReactNode, title: string, description: string }) {
  return (
    <div className="p-6 rounded-2xl border border-border bg-card hover:border-primary/30 transition-colors">
      <div className="w-12 h-12 rounded-xl bg-primary/10 flex items-center justify-center text-primary mb-4">
        {icon}
      </div>
      <h3 className="font-bold text-base mb-2">{title}</h3>
      <p className="text-muted-foreground text-xs leading-relaxed">{description}</p>
    </div>
  )
}

