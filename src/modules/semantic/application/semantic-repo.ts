// Semantic repository interface
import {SemanticOutput} from '@/src/modules/semantic/domain/semantic-domain.ts';

export interface semanticRepo
{
    analyze(tokens: any[]): Promise<SemanticOutput>;
}