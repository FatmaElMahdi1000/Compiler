import {LexicalCategory} from "@/src/modules/lexicaldefinitions/infrastructure/schema.ts";
//Lexer or scanner
//in the schema we've scan result
//includes: tokens[], errors[], symbols[]

//Token Interface:
export interface token
{
    lexeme: string,
    category: LexicalCategory,
    line: number,
    column: number
}


//errors
// export interface error
// {
//     message: string;
//     lexeme: string;
//     line: number;
//     column: number;
// }


//symbol

export interface SymbolInfo
{
    name: string;
    line: number;
    column: number;
}

//error in detail :
export interface LexerError {
    message: string;
    lexeme: string;
    line: number;
    column: number;
}


//Final Result: //combination of them all:
export interface scannerResult
{
    tokens: token[],
    errors: LexerError[],
    symbols: SymbolInfo[]
}
