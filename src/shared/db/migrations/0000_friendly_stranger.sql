CREATE TABLE "lexical_definitions" (
	"id" uuid PRIMARY KEY DEFAULT gen_random_uuid() NOT NULL,
	"lexeme" text NOT NULL,
	"category" text NOT NULL,
	"example" text,
	CONSTRAINT "category__Example" UNIQUE("category","example")
);
