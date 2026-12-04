export type Difficulty = 'easy' | 'medium' | 'hard';

/** Frontmatter of one question file in content/<section>/<topic>/qNNN.md */
export interface QuestionMeta {
  id: string;            // stable, e.g. "s1-q137". Never reused.
  number: number;        // display number from the source document
  title: string;         // question text
  order: number;         // position inside the topic
  aliasOf?: string;      // id of the canonical question (duplicates)
  difficulty?: Difficulty;
  tags?: string[];
  status?: 'todo' | 'draft' | 'done';
  reviewed?: string;     // YYYY-MM-DD, set only by an independent reviewer
}

export interface Question extends QuestionMeta {
  sectionId: string;
  topicId: string;
  body: string;          // markdown answer ('' until the section chunk loads, or for aliases / todo)
  hasBody: boolean;      // shipped answer exists; body may still be loading
}

/** Metadata shipped in virtual:content-index (no answer body). */
export interface IndexQuestion extends QuestionMeta {
  sectionId: string;
  topicId: string;
  hasBody: boolean;
  excerpt: string;
}

export interface Topic { id: string; title: string; order: number; }
export interface SectionInfo { id: string; title: string; order: number; description?: string; }
