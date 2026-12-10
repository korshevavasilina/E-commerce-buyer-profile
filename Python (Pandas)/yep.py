# %%
import pandas as pd
import matplotlib.pyplot as plt
df = pd.read_csv('2019-Oct.csv', nrows = 1000000)
df['event_time'] = pd.to_datetime(df['event_time'])

# уникальные пользователи на этапе
funnel = df.groupby('event_type')['user_id'].nunique().reset_index()
funnel.columns = ['stage', 'users']

order = ['view', 'cart', 'purchase']
funnel['stage'] = pd.Categorical(funnel['stage'], categories=order, ordered=True)
funnel = funnel.sort_values('stage').reset_index(drop=True)
# доля от предыдущего (конверсия от предыдущего)
funnel['conversion_from_prev'] = (funnel['users']/funnel['users'].shift(1)*100).round(1)
# доля от первого этапа (конверсия общая)
funnel['conversion_from_first'] = (funnel['users']/funnel['users'].iloc[0]*100).round(1)
# отток
funnel['dropoff'] = (100 - funnel['conversion_from_prev']).round(1)

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.barh(funnel['stage'], funnel['users'], color=['#4C72B0', '#DD8452', '#55A868'])
ax.invert_yaxis()  # view сверху
ax.set_xlabel('Уникальные пользователи')
ax.set_title('Воронка конверсии: view → cart → purchase')

# Подписи с цифрами
for bar, users, conv in zip(bars, funnel['users'], funnel['conversion_from_first']):
    ax.text(bar.get_width() + 500, bar.get_y() + bar.get_height()/2,
            f'{users:,} ({conv}%)', va='center')

plt.tight_layout()
'''plt.savefig('funnel.png', dpi=150)
plt.show()'''





# %%
