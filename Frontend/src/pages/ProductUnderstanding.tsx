import { useState } from "react";
import { BrainCircuit, CheckCircle2, LoaderCircle, Sparkles } from "lucide-react";
import {
  understandProduct,
  confirmProduct,
  type ProductConfirmationResponse,
  type ProductUnderstandingResult,
} from "../services/api";

const fieldClass = "mt-2 w-full rounded-lg border border-slate-700 bg-slate-950/70 px-3 py-2.5 text-sm text-slate-100 outline-none transition focus:border-cyan-500";
const labelClass = "text-sm font-medium text-slate-300";

export default function ProductUnderstanding() {
  const [company, setCompany] = useState("TCS");
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [problem, setProblem] = useState("");
  const [features, setFeatures] = useState("");
  const [customers, setCustomers] = useState("");
  const [market, setMarket] = useState("India");
  const [result, setResult] = useState<ProductUnderstandingResult | null>(null);
  const [confirmed, setConfirmed] = useState(false);
  const [confirmation, setConfirmation] = useState<ProductConfirmationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);
    setConfirmed(false);
    setConfirmation(null);
    try {
      const data = await understandProduct({
        company_name: company.trim() || undefined,
        product_name: name,
        description,
        problem_statement: problem,
        key_features: features.split(/[,\n]/).map((item) => item.trim()).filter(Boolean),
        target_customers: customers,
        target_market: market,
      });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to understand the product.");
    } finally {
      setLoading(false);
    }
  }

  async function handleConfirm() {
    if (!result || confirmed || loading) return;
    setLoading(true);
    setError(null);
    try {
      const saved = await confirmProduct(company, result);
      setConfirmation(saved);
      setConfirmed(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to save the confirmed product.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <section>
        <div className="flex items-center gap-3">
          <div className="rounded-xl border border-cyan-500/20 bg-cyan-500/10 p-3 text-cyan-300">
            <BrainCircuit size={23} />
          </div>
          <div>
            <h2 className="text-xl font-semibold text-slate-100">Product Understanding</h2>
            <p className="mt-1 text-sm text-slate-400">Describe the proposed product before market and risk analysis begins.</p>
          </div>
        </div>
      </section>

      <form onSubmit={handleSubmit} className="rounded-xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
        <div className="mb-5">
          <h3 className="font-semibold text-slate-100">Product proposal details</h3>
          <p className="mt-1 text-xs text-slate-500">Use a clear description of what the product does, who uses it and what problem it solves.</p>
        </div>
        <div className="grid gap-5 md:grid-cols-2">
          <label className={labelClass}>Company name
            <input className={fieldClass} value={company} onChange={(e) => setCompany(e.target.value)} placeholder="e.g. TCS" />
          </label>
          <label className={labelClass}>Product name <span className="text-rose-400">*</span>
            <input required className={fieldClass} value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. AI Enterprise Automation Platform" />
          </label>
          <label className={`${labelClass} md:col-span-2`}>Brief product description <span className="text-rose-400">*</span>
            <textarea required minLength={20} rows={4} className={fieldClass} value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Explain what the product is, how it works and what it helps customers do. Provide at least 20 characters." />
          </label>
          <label className={`${labelClass} md:col-span-2`}>Problem the product solves
            <textarea rows={3} className={fieldClass} value={problem} onChange={(e) => setProblem(e.target.value)} placeholder="What business problem or customer need does it address?" />
          </label>
          <label className={labelClass}>Key features
            <textarea rows={3} className={fieldClass} value={features} onChange={(e) => setFeatures(e.target.value)} placeholder="Separate features with commas or new lines" />
          </label>
          <label className={labelClass}>Target customers
            <textarea rows={3} className={fieldClass} value={customers} onChange={(e) => setCustomers(e.target.value)} placeholder="e.g. banks, large enterprises, manufacturers" />
          </label>
          <label className={labelClass}>Target market / geography
            <input className={fieldClass} value={market} onChange={(e) => setMarket(e.target.value)} placeholder="e.g. India, Southeast Asia" />
          </label>
        </div>
        {error && <p role="alert" className="mt-5 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-300">{error}</p>}
        <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 pt-5">
          <p className="text-xs text-slate-500">This first version creates a preliminary rule-based profile for review.</p>
          <button disabled={loading} type="submit" className="inline-flex items-center gap-2 rounded-lg bg-cyan-500 px-4 py-2.5 text-sm font-semibold text-slate-950 transition hover:bg-cyan-400 disabled:cursor-not-allowed disabled:opacity-60">
            {loading ? <LoaderCircle size={16} className="animate-spin" /> : <Sparkles size={16} />}
            {loading ? "Understanding product…" : "Understand Product"}
          </button>
        </div>
      </form>

      {result && (
        <section className="space-y-4 rounded-xl border border-slate-800 bg-slate-900/60 p-5 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3">
            <div>
              <h3 className="text-lg font-semibold text-slate-100">Extracted product profile</h3>
              <p className="mt-1 text-sm text-slate-400">Review these details and correct the proposal before agent analysis.</p>
            </div>
            <span className="rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1 text-xs text-amber-300">Confirmation required</span>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            <ProfileItem label="Product" value={result.product_profile.product_name} />
            <ProfileItem label="Suggested category" value={result.product_profile.product_category_suggestion} />
            <ProfileItem label="Problem to solve" value={result.product_profile.problem_to_solve} />
            <ProfileItem label="Target customers" value={result.product_profile.target_customers} />
            <ProfileItem label="Target market" value={result.product_profile.target_market} />
            <ProfileItem label="Extraction confidence" value={`${Math.round(result.extraction.confidence * 100)}% (rule coverage indicator)`} />
          </div>
          <ProfileItem label="Market research directions" value={result.market_research_directions.join(" · ")} />
          <ProfileItem label="Risk assessment directions" value={result.risk_assessment_directions.join(" · ")} />
          <div className="rounded-lg border border-amber-500/20 bg-amber-500/5 p-3 text-xs leading-5 text-amber-200">{result.extraction.notice}</div>
          <button type="button" onClick={handleConfirm} disabled={confirmed || loading} className="inline-flex items-center gap-2 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-4 py-2.5 text-sm font-medium text-emerald-300 disabled:opacity-70">
            <CheckCircle2 size={16} /> {confirmed ? "Profile saved and analysis started" : "Confirm product and run analysis"}
          </button>
          {confirmation && (
            <div className="space-y-4 rounded-lg border border-emerald-500/20 bg-emerald-500/5 p-4">
              <div>
                <p className="text-sm font-semibold text-emerald-300">Product proposal saved</p>
                <p className="mt-1 text-xs text-slate-400">Proposal ID: {confirmation.proposal.proposal_id}</p>
              </div>
              <p className="text-sm text-slate-200">{confirmation.report.decision}</p>
              <p className="text-xs text-amber-300">Preliminary profile-based assessment only. No verified external market or risk datasets have been integrated yet.</p>
              <div className="grid gap-3 md:grid-cols-2">
                <AgentReport title="MA-01 · Market Analyst" agent={confirmation.report.market_analysis.agent} data={confirmation.report.market_analysis.analysis} />
                <AgentReport title="RA-01 · Risk Analyst" agent={confirmation.report.risk_analysis.agent} data={confirmation.report.risk_analysis.analysis} />
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

function ProfileItem({ label, value }: { label: string; value: string }) {
  return <div className="rounded-lg border border-slate-800 bg-slate-950/40 p-3"><p className="text-xs font-medium uppercase tracking-wide text-slate-500">{label}</p><p className="mt-2 text-sm leading-6 text-slate-200">{value || "Not provided"}</p></div>;
}


function AgentReport({ title, agent, data }: { title: string; agent: string; data: Record<string, unknown> }) {
  return (
    <div className="rounded-lg border border-slate-700 bg-slate-950/50 p-3">
      <h4 className="text-sm font-semibold text-slate-100">{title}</h4>
      <p className="mt-1 text-xs text-slate-500">Executed by {agent}</p>
      <dl className="mt-3 space-y-2">
        {Object.entries(data).map(([key, value]) => (
          <div key={key}>
            <dt className="text-[11px] uppercase tracking-wide text-slate-500">{key.replaceAll("_", " ")}</dt>
            <dd className="mt-0.5 text-xs leading-5 text-slate-300">{Array.isArray(value) ? value.join(" · ") : String(value ?? "Not available")}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
