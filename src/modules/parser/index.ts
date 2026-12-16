// Parser module barrel following lexicalDefinitions/index.ts pattern
import {parserRepo} from '@/src/modules/parser/application/parser-repo.ts';
import {parserDrizzleRepo} from '@/src/modules/parser/infrastructure/parser-Drizzle-Repo.ts';
import {ParserService} from '@/src/modules/parser/application/parser-service.ts';

// Create service with repo injected
export function createParserService(defRepo: parserRepo = new parserDrizzleRepo())
{
    return new ParserService(defRepo);
}
