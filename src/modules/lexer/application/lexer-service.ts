// Lexer service following lexicalDefinitions pattern
import {LexerRepo} from '@/src/modules/lexer/application/lexer-Repo.ts';
import {scannerResult} from '@/src/modules/lexer/domain/lexer.ts';

export class LexerService
{
    constructor(readonly repo: LexerRepo) {}

    async scan(sourceCode: string, definitions: any[]): Promise<scannerResult>
    {
        const result = await this.repo.scan(sourceCode, definitions);
        // execute save in drizzle repo (called from service)
        try {
            await this.repo.saveScan(sourceCode, result);
        } catch {
            // ignore persistence errors
        }
        return result;
    }

    async saveScan(sourceCode: string, result: scannerResult): Promise<void>
    {
        return this.repo.saveScan(sourceCode, result);
    }
}