import { NextResponse } from "next/server";
import { createLexerService } from "@/src/modules/lexer/index.ts";
import { createDefinitionService } from "@/src/modules/lexicaldefinitions/index.ts";

export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const sourceCode = body?.sourceCode;
    if (!sourceCode || typeof sourceCode !== "string") {
      return NextResponse.json({ error: "sourceCode is required" }, { status: 400 });
    }

    let definitions: any[] = [];
    try {
      const defService = createDefinitionService();
      definitions = await defService.getDefinitions();
    } catch {
      // Fallback: scanner has built-in rules for common C tokens
      definitions = [];
    }

    const lexer = createLexerService();
    const result = await lexer.scan(sourceCode, definitions);

    return NextResponse.json({ success: true, result });
  } catch (error) {
    return NextResponse.json(
      { error: "Lexer analysis failed", message: error instanceof Error ? error.message : "Unknown error" },
      { status: 500 }
    );
  }
}
