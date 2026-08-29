"use client"
import { useState } from "react"
import { useRouter } from "next/navigation"
import { Upload, FileText, ArrowLeft, Loader2, CheckCircle, Zap, ShieldAlert } from "lucide-react"

export default function UploadPage() {
  const router = useRouter()
  const [file, setFile] = useState<File | null>(null)
  const [name, setName] = useState("")
  const [title, setTitle] = useState("")
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [error, setError] = useState("")

  const handleFile = (f: File) => {
    if (f.type === "application/pdf") { setFile(f); setError(""); }
    else setError("Only PDF files accepted")
  }

  const submit = async () => {
    if (!file || !name || !title) { setError("Fill all fields"); return; }
    setUploading(true); setError("")
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080"
    try {
      const createRes = await fetch(`${apiUrl}/api/contracts`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, document_title: title })
      })
      if (!createRes.ok) throw new Error("Failed to initialize contract record")
      const contract = await createRes.json()

      const formData = new FormData()
      formData.append("file", file)
      const upRes = await fetch(`${apiUrl}/api/contracts/${contract.id}/upload`, { method: "POST", body: formData })
      const data = await upRes.json()
      if (!upRes.ok) throw new Error(data.detail || "Upload failed")
      
      setResult(data)
      setTimeout(() => router.push(`/dashboard?id=${contract.id}`), 1800)
    } catch (err: any) { setError(err.message) }
    finally { setUploading(false) }
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <div className="max-w-2xl mx-auto px-6 py-12">
        <button onClick={() => router.push("/")} className="flex items-center gap-2 text-muted-foreground hover:text-foreground mb-8 text-sm">
          <ArrowLeft className="w-4 h-4" />Back to Portfolio
        </button>
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-primary/10 text-primary text-xs font-semibold mb-3">
          <Zap className="w-3.5 h-3.5" /> Taskmaster Autonomous Workflow
        </div>
        <h1 className="text-3xl font-bold mb-2">Ingest & Auto-Audit Contract</h1>
        <p className="text-muted-foreground mb-8 text-sm">
          Upload a legal contract PDF. The backend autonomous worker will asynchronously parse clauses,
          evaluate auto-renewal lock-in risks, benchmark liabilities against your portfolio, and generate alerts without manual prompts.
        </p>
        <div className="space-y-6">
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Contract Identifier / Nickname</label>
            <input type="text" value={name} onChange={e => setName(e.target.value)} placeholder="e.g., Cloudflare Master MSA 2026" className="w-full px-4 py-3 rounded-xl bg-secondary border border-border focus:border-primary focus:outline-none text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">Formal Legal Title</label>
            <input type="text" value={title} onChange={e => setTitle(e.target.value)} placeholder="e.g., Master Services and License Agreement" className="w-full px-4 py-3 rounded-xl bg-secondary border border-border focus:border-primary focus:outline-none text-sm" />
          </div>
          <div onDragOver={e => e.preventDefault()} onDrop={e => { e.preventDefault(); e.dataTransfer.files[0] && handleFile(e.dataTransfer.files[0]) }} className="border-2 border-dashed border-border rounded-2xl p-10 text-center hover:border-primary/50 transition-colors cursor-pointer bg-card">
            <input type="file" accept=".pdf" onChange={e => e.target.files?.[0] && handleFile(e.target.files[0])} className="hidden" id="pdf-upload" />
            <label htmlFor="pdf-upload" className="cursor-pointer block">
              {file ? (
                <div className="flex flex-col items-center gap-2">
                  <FileText className="w-10 h-10 text-primary" />
                  <p className="font-semibold text-sm">{file.name}</p>
                  <p className="text-xs text-muted-foreground">{(file.size / (1024 * 1024)).toFixed(2)} MB • Ready for autonomous dispatch</p>
                </div>
              ) : (
                <div className="flex flex-col items-center gap-3">
                  <Upload className="w-10 h-10 text-muted-foreground" />
                  <p className="font-medium text-sm">Drop legal PDF here or click to browse</p>
                  <p className="text-xs text-muted-foreground">Supports contracts, NDAs, MSAs, SLAs up to 25MB</p>
                </div>
              )}
            </label>
          </div>
          {error && <div className="p-4 rounded-xl bg-destructive/10 border border-destructive/20 text-destructive text-sm">{error}</div>}
          {result && (
            <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center gap-3">
              <CheckCircle className="w-5 h-5 shrink-0" />
              <div>
                <p className="font-semibold text-sm">Autonomous Job Dispatched (Status: {result.status})</p>
                <p className="text-xs text-emerald-400/80">{result.message} Redirecting to live audit view...</p>
              </div>
            </div>
          )}
          <button onClick={submit} disabled={uploading || !file || !name || !title} className="w-full py-4 rounded-xl bg-primary text-primary-foreground font-semibold text-base hover:opacity-90 disabled:opacity-50 transition-opacity flex items-center justify-center gap-2 shadow-lg shadow-primary/20">
            {uploading ? <><Loader2 className="w-5 h-5 animate-spin" />Dispatching Autonomous Pipeline...</> : <>Ingest & Run Autonomous Audit</>}
          </button>
        </div>
      </div>
    </div>
  )
}
