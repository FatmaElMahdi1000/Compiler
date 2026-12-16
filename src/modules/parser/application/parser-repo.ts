// Parser repository interface following lexicalDefinitions pattern
import {ParserOutput, ParserToken} from '@/src/modules/parser/domain/parser-domain.ts';

//interface(contract) implemented later by the infrastructure repo
//NOTE: the parser receives TOKENS from the Lexer/Scanner - never raw source code.
export interface parserRepo
{
    parseTokens(tokens: ParserToken[]): Promise<ParserOutput>;
}
