"""Public-only GitHub GraphQL query for profile metrics and commit subjects."""

PUBLIC_PROFILE_QUERY = """query($login: String!) {
  user(login: $login) {
    login
    name
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 50) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        url
        primaryLanguage { name color }
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 10) {
                nodes { messageHeadline committedDate }
              }
            }
          }
        }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    pullRequests { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date contributionCount }
        }
      }
    }
  }
}"""
