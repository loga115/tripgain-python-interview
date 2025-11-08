import pandas as pd
import os

#q1
ds = pd.read_csv("matches.csv")
print(ds.shape[0])
print(', '.join([i for i in ds.columns]))
print(ds.head(5))
print(ds.describe())

#q2 Which player has won the most “Player of the Match” awards in games decided on the final ball?
result = ds[(ds['win_by_runs'] == 1) | (ds['win_by_wickets'] == 1)]
# print(result[['id', 'player_of_match']])
result = result.groupby('player_of_match').size().sort_values(ascending=False).head(1)
print('player of the match:', result.index[0], ' ', result.iloc[0])

#q3 At Wankhede Stadium, is it more common to win by batting first (runs) or by batting second (wickets)?
ds2 = ds[ds['venue'] == 'Wankhede Stadium']
b1 = ds2[ds2['win_by_runs'] > 0].shape[0]
b2 = ds2[ds2['win_by_wickets'] > 0].shape[0]
if b1 > b2:
    print("win by batting first more common")
else:
    print("win by batting second more common")

#4. victory margin was greater than 50 runs
r = ds[ds['win_by_runs'] > 50]
r = r.groupby('winner').size().sort_values(ascending=False).head(1)
print('best team: ', r)

#5  team that won the toss also set a target and won the match
toss = ds[ds['toss_winner'] == ds['winner']]
toss = toss[toss['win_by_runs'] > 0]
print('times team has won match: ',toss.shape[0])


#6. kkr umpire1 umpire2 max umpire
kkr = ds[(ds['team1'] == 'Kolkata Knight Riders') | (ds['team2'] == 'Kolkata Night Riders')]
umps = pd.concat([kkr['umpire1'], kkr['umpire2']]).dropna()
# print(umps.head(5))
umps = umps.value_counts().head(1)
print('Most common Umpire:', umps)


