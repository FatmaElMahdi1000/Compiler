// Lexer module barrel following lexicalDefinitions/index.ts pattern
import {db} from 'src/db/client.ts';
import {lexerImpl} from '@/src/modules/lexer/infrastructure/lexer-drizzle-Repo.ts';
import {LexerService} from '@/src/modules/lexer/application/lexer-service.ts';

// Create service with repo injected
export function createLexerService(defRepo = new lexerImpl(db))
{
    return new LexerService(defRepo);
}
