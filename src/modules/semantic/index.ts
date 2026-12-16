// Semantic module barrel following lexicalDefinitions/index.ts pattern
import {semanticRepo} from '@/src/modules/semantic/application/semantic-repo.ts';
import {semanticDrizzleRepo} from '@/src/modules/semantic/infrastructure/semantic-Drizzle-Repo.ts';
import {SemanticService} from '@/src/modules/semantic/application/semantic-service.ts';

// Create service with repo injected
export function createSemanticService(defRepo: semanticRepo = new semanticDrizzleRepo())
{
    return new SemanticService(defRepo);
}
