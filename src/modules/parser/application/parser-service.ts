// Parser service following lexicalDefinitions pattern
import {parserRepo} from '@/src/modules/parser/application/parser-repo.ts';
import {ParserOutput, ParserToken} from '@/src/modules/parser/domain/parser-domain.ts';

export class ParserService
{
    constructor(readonly repo: parserRepo) {}

    // The parser consumes ONLY the tokens produced by the Lexer/Scanner.
    // It never tokenizes source code itself.
    async parseTokens(tokens: ParserToken[]): Promise<ParserOutput>
    {
        return this.repo.parseTokens(tokens);
    }
}
