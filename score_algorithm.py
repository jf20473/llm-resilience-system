def get_score_algorithmic(features):
    
    # add a score of 10 for each restriction

    score = 0
    score += features[0]*10 + features[1]*10 + features[2]*10

    # get the percentage of source files that need completing, multiply by 50, add to score
    if features[5] <= 0.9:
        score += features[5]*10
    else:
        score += features[5]*40

    # add the number of methods to the score
    score += features[4]  
    
    # add 5 for each source file
    score += features[3]*5 

    # bound the score at 1-99
    score = int(score)
    if score < 1:
        return 1
    elif score > 99:
        return 99
    return int(score)
     