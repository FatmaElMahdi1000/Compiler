// Semantic domain types following lexicalDefinition pattern
import {z} from 'zod';

// Semantic error types
export const semanticErrorSchema = z.object({
    category: z.enum(['undeclared_variable', 'type_incompatibility', 'invalid_operand', 'invalid_operator', 'invalid_condition']),
    message: z.string(),
    identifier: z.string().optional(),
    expression: z.string().optional(),
    line: z.number(),
    column: z.number().optional(),
    hint: z.string().optional(),
});

export type SemanticError = z.infer<typeof semanticErrorSchema>;

export const semanticOutputSchema = z.object({
    valid: z.boolean(),
    errors: z.array(semanticErrorSchema),
    symbolTable: z.array(z.object({
        name: z.string(),
        type: z.string(),
        line: z.number(),
        column: z.number(),
        scope: z.string(),
    })),
});

export type SemanticOutput = z.infer<typeof semanticOutputSchema>;