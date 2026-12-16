import { NextResponse } from "next/server";
import { createSemanticService } from "@/src/modules/semantic/index.ts";

export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const tokens = body?.tokens;
    if (!Array.isArray(tokens)) {
      return NextResponse.json({ error: "tokens array is required" }, { status: 400 });
    }

    const service = createSemanticService();
    const result = await service.analyze(tokens);
    return NextResponse.json({ success: true, result });
  } catch (error) {
    return NextResponse.json(
      { error: "Semantic analysis failed", message: error instanceof Error ? error.message : "Unknown error" },
      { status: 500 }
    );
  }
}
