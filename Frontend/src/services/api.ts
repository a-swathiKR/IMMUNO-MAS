import type { Agent, HealthResponse } from "../types";

export const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function fetchJSON<T>(endpoint: string): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`);

  if (!response.ok) {
    throw new Error(
      `Backend request failed: ${endpoint} (HTTP ${response.status})`,
    );
  }

  return (await response.json()) as T;
}

export async function getAgents(): Promise<Agent[]> {
  const data = await fetchJSON<unknown>("/agents");

  let records: unknown[] = [];

  if (Array.isArray(data)) {
    records = data;
  } else if (data && typeof data === "object") {
    const object = data as Record<string, unknown>;

    if (Array.isArray(object.agents)) {
      records = object.agents;
    } else if (Array.isArray(object.data)) {
      records = object.data;
    }
  }

  if (records.length === 0) {
    throw new Error(
      "No agent records found in the /agents response. Check the API response.",
    );
  }

  return records.map((item, index): Agent => {
    const record = item as Record<string, unknown>;

    const agentId = String(
      record.agent_id ?? record.agentId ?? record.id ?? `AGENT-${index + 1}`,
    );

    const rawStatus = String(
      record.status ?? record.raw_status ?? record.state ?? "UNKNOWN",
    );

    const status = rawStatus.toUpperCase();

    return {
      id: agentId,
      agent_id: agentId,
      name: String(record.name ?? agentId),
      role: String(record.role ?? ""),
      status: rawStatus,
      raw_status: String(record.raw_status ?? rawStatus),
      designation: String(record.designation ?? ""),
      warn_count: Number(record.warn_count ?? record.total_warnings ?? 0),
      total_warnings: Number(record.total_warnings ?? record.warn_count ?? 0),
      total_quarantines: Number(record.total_quarantines ?? 0),
      is_active_backup: Boolean(record.is_active_backup ?? false),
      available:
        typeof record.available === "boolean"
          ? record.available
          : ["HEALTHY", "ACTIVE", "ONLINE", "STANDBY"].includes(status),
    };
  });
}

export function getHealth(): Promise<HealthResponse> {
  return fetchJSON<HealthResponse>("/health");
}


export interface ProductUnderstandingInput {
  company_name?: string;
  product_name: string;
  description: string;
  problem_statement?: string;
  key_features: string[];
  target_customers?: string;
  target_market?: string;
}

export interface ProductUnderstandingResult {
  product_profile: {
    product_name: string;
    product_category_suggestion: string;
    purpose_summary: string;
    problem_to_solve: string;
    key_features: string[];
    target_customers: string;
    target_market: string;
  };
  market_research_directions: string[];
  risk_assessment_directions: string[];
  extraction: {
    method: string;
    confidence: number;
    requires_user_confirmation: boolean;
    notice: string;
  };
}

export async function understandProduct(
  input: ProductUnderstandingInput,
): Promise<ProductUnderstandingResult> {
  const response = await fetch(`${API_BASE}/products/understand`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });

  if (!response.ok) {
    let message = `Product understanding failed (HTTP ${response.status})`;
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) message = body.detail;
    } catch {
      // Keep the generic HTTP error when the response is not JSON.
    }
    throw new Error(message);
  }

  return (await response.json()) as ProductUnderstandingResult;
}


export interface ProductConfirmationResponse {
  message: string;
  proposal: {
    proposal_id: string;
    status: string;
    created_at: string;
    product_profile: ProductUnderstandingResult["product_profile"];
  };
  report: {
    decision_status: string;
    decision: string;
    market_analysis: { agent: string; analysis: Record<string, unknown> };
    risk_analysis: { agent: string; analysis: Record<string, unknown> };
    failover: Record<string, unknown>;
  };
}

export async function confirmProduct(
  companyName: string,
  result: ProductUnderstandingResult,
): Promise<ProductConfirmationResponse> {
  const response = await fetch(`${API_BASE}/products/confirm`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      company_name: companyName || undefined,
      product_profile: result.product_profile,
      market_research_directions: result.market_research_directions,
      risk_assessment_directions: result.risk_assessment_directions,
      extraction: result.extraction,
    }),
  });
  if (!response.ok) {
    let message = `Product confirmation failed (HTTP ${response.status})`;
    try {
      const body = (await response.json()) as { detail?: string };
      if (body.detail) message = body.detail;
    } catch {
      // Keep generic HTTP error.
    }
    throw new Error(message);
  }
  return (await response.json()) as ProductConfirmationResponse;
}
