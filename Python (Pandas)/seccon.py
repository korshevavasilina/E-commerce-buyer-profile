# %%
import pandas as pd
import matplotlib.pyplot as plt
# функция расчёта воронки для олного сегмента
def funnel_for_segment(data, segment_col, segment_value):
    sub = data[data[segment_col]==segment_value]
    order = ['view', 'cart', 'purchase']
    f = sub.groupby('event_type')['user_id'].nunique().reindex(order, fill_value=0).reset_index()
    f.columns = ['stage', 'users']

    # доля от предыдущего (конверсия от предыдущего)
    f['conversion_from_prev'] = (f['users']/f['users'].shift(1)*100).round(1)
    # доля от первого этапа (конверсия общая)
    f['conversion_from_first'] = (f['users']/f['users'].iloc[0]*100).round(1)
    # отток
    f['dropoff'] = (100 - f['conversion_from_prev']).round(1)
    f['segment'] = segment_value
    return f

df = pd.read_csv('2019-Oct.csv', nrows=1000000)
df['event_time'] = pd.to_datetime(df['event_time'])

# дата первого события
first_event = df.groupby('user_id')['event_time'].min().reset_index()
first_event.columns = ['user_id', 'first_seen']

# середина всего времени
cutoff = df['event_time'].min() + (df['event_time'].max() - df['event_time'].min()) / 2
# новый или возвратившийся пользователь
first_event['user_type'] = first_event['first_seen'].apply(lambda x: 'new' if x >= cutoff else 'returning')
df = df.merge(first_event[['user_id','user_type']], on='user_id', how='left')

# расчёт для сегментов
funnel_new = funnel_for_segment(df, 'user_type', 'new')
funnel_ret = funnel_for_segment(df, 'user_type', 'returning')
funnel_all = pd.concat([funnel_new, funnel_ret])

pivot = funnel_all.pivot(index='stage', columns='segment', values='conversion_from_first')
pivot = pivot.reindex(['view', 'cart', 'purchase'])

fig, ax = plt.subplots(figsize=(8, 5))

for seg, color in [('new', '#DD8452'), ('returning', '#4C72B0')]:
    sub = funnel_all[funnel_all['segment'] == seg]
    ax.plot(sub['stage'], sub['conversion_from_first'], marker='o', label=seg, color=color)
    for _, row in sub.iterrows():
        ax.annotate(f"{row['conversion_from_first']}%", (row['stage'], row['conversion_from_first']),
                    textcoords='offset points', xytext=(0, 8), ha='center', fontsize=9)

ax.set_ylabel('Конверсия от view, %')
ax.set_title('Воронка: новые vs возвращающиеся')
ax.legend()
plt.tight_layout()
'''plt.savefig('funnel_segments.png', dpi=150)
plt.show()'''

# таблица оттока
dropoff_pivot = funnel_all.pivot(index='stage', columns='segment', values='dropoff')
print(funnel_ret, funnel_new, pivot)
#print(dropoff_pivot)
# %%
