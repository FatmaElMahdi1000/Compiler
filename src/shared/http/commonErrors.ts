

export class AppError extends Error
{
    constructor(
        readonly status: number,
        readonly code: string,
        message: string,
        details?: unknown, //details is optional here
    )
    {
        super(message); //inherited from the parent Error, other attributes are child's attribute
        // Overrides the default Error name ("Error") with our custom class name.
        // Useful for identifying this error when debugging.
        this.name = 'AppError';
    }

}

const badRequest=
    (code: string, message: string, details: unknown) => new AppError(400, code, message, details);