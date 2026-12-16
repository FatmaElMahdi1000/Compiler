import { NextResponse } from "next/server";
import { createParserService } from "@/src/modules/parser/index.ts";

export const dynamic = "force-dynamic";

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const tokens = body?.tokens;

    // Pipeline requirement: the parser receives ONLY the token stream
    // produced by the Lexer/Scanner. It never tokenizes source code itself.
    if (!Array.isArray(tokens)) {
      return NextResponse.json(
        { error: "tokens array is required (tokens produced by the lexer)" },
        { status: 400 }
      );
    }

    const service = createParserService();
    const result = await service.parseTokens(tokens);
    return NextResponse.json({ success: true, result });
  } catch (error) {
    return NextResponse.json(
      { error: "Parser failed", message: error instanceof Error ? error.message : "Unknown error" },
      { status: 500 }
    );
  }
}
