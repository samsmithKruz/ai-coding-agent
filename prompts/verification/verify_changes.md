Compare these two versions of a file and identify any issues:

## Original Version:
cat > prompts/verification/verify_changes.md << 'EOF'
Compare these two versions of a file and identify any issues:

## Original Version:
{{original_content}}

text

## Modified Version:
{{new_content}}

text

Please check:
1. Are there any syntax errors?
2. Is any existing functionality removed?
3. Are the new features properly added?
4. Any potential issues with the changes?

Provide a brief analysis.
