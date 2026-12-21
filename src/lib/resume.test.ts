import { describe, it, expect } from 'vitest';
import { resumeSchema, type Resume } from './schemas';
import fs from 'fs';
import path from 'path';

describe('Resume Data Canonical Integrity', () => {
  const getResumeRaw = (): string => {
    const filePath = path.join(process.cwd(), 'src/content/resume.json');
    return fs.readFileSync(filePath, 'utf-8');
  };

  const getResumeData = (): Resume => {
    return resumeSchema.parse(JSON.parse(getResumeRaw()));
  };

  it('validates against the strict resumeSchema', () => {
    const raw = getResumeData();
    const result = resumeSchema.safeParse(raw);
    expect(result.success).toBe(true);
  });

  it('contains exactly 3 experience entries', () => {
    const raw = getResumeData();
    const expSection = raw.sections.find(
      (section) => section.kind === 'experiences'
    );
    if (!expSection) throw new Error('Experience section is missing');
    expect(expSection.entries.length).toBe(3);
  });

  it('contains the 4 featured project entries in order', () => {
    const raw = getResumeData();
    const projSection = raw.sections.find(
      (section) => section.kind === 'projects'
    );
    if (!projSection) throw new Error('Projects section is missing');
    expect(projSection.entries.map((entry) => entry.title)).toEqual([
      'Greyfield',
      'KubeSentinel',
      'Agentic IaC',
      'Vendor Assurance Desk',
    ]);
  });

  it('excludes unattributed NIDS projects', () => {
    const raw = getResumeData();
    const projSection = raw.sections.find(
      (section) => section.kind === 'projects'
    );
    if (!projSection) throw new Error('Projects section is missing');
    const allProjectTitles = projSection.entries.map((entry) =>
      entry.title.toLowerCase()
    );

    expect(
      allProjectTitles.some((t: string) =>
        t.includes('network intrusion detection system')
      )
    ).toBe(false);
    expect(
      allProjectTitles.some((t: string) => t.includes('nids'))
    ).toBe(false);
  });

  it('includes the approved responsible-disclosure sentence and follows formatting rules', () => {
    const text = getResumeRaw();
    const raw = getResumeData();
    expect(raw.header.subtitle.join(' ')).toContain(
      'I was recently acknowledged through the responsible disclosure program of an enterprise data and AI platform serving Fortune 100 companies.'
    );
    expect(text).not.toContain('\u2014');
    expect(text).not.toMatch(/\bJava\b/);
  });

  it('includes 12 unique merged upstream PR links', () => {
    const raw = getResumeData();
    const contribSection = raw.sections.find(
      (section) => section.kind === 'contributions'
    );
    if (!contribSection) throw new Error('Contributions section is missing');
    const prUrls = new Set(
      contribSection.bullets
        .join(' ')
        .match(/https:\/\/github\.com\/[^/]+\/[^/]+\/pull\/\d+/g) ?? []
    );
    expect(prUrls.size).toBe(12);
  });
});
