def calculate_score(leaks, aliases, social_profiles):
    score = 100

    # Calculate leaks penalty
    num_leaks = len(leaks) if leaks else 0
    score -= min(num_leaks * 10, 50)

    # Calculate aliases penalty
    if isinstance(aliases, dict):
        num_aliases_found = sum(1 for found in aliases.values() if found)
    else:
        num_aliases_found = len(aliases) if aliases else 0
    score -= min(num_aliases_found * 5, 25)

    # Calculate social profiles penalty
    num_social = len(social_profiles) if social_profiles else 0
    score -= min(num_social * 3, 25)

    return max(0, score)
