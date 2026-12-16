//application repo: interface:
import {scannerResult} from "@/src/modules/lexer/domain/lexer.ts";
import {LexicalOutputSchema} from "@/src/modules/lexicaldefinitions/domain/lexicalDefinition.ts";

export interface LexerRepo
{
    //no async or function keywords
    //NOTE: We pass DefinitionsOutputSchema[], not the actual Drizzle table and not LexicalDefinition[].
    scan(sourceCode: string, definitions: LexicalOutputSchema[]): Promise<scannerResult>;

    //save scan in the scanResult table created by Drizzle:
    saveScan(sourceCode: string, result: scannerResult): Promise<void>;

}
