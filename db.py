import streamlit as st
import pymysql
import pandas as pd

#数据库连接
def get_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='123456',  
        database='artistmanagement',
        charset='utf8mb4'
    )

#页面设置
st.set_page_config(page_title="艺人管理系统", layout="wide")
st.title("JYP 艺人信息管理系统")

#侧边栏菜单
menu = st.sidebar.radio("功能", [
    "删除艺人",
    "关联艺人到作品（触发器演示）",
    "调整合约分成（存储过程演示）",
    "活跃艺人收入"
    ])
    

#删除艺人
if menu == "删除艺人":
    st.subheader("删除艺人")
    
    artist_id = st.number_input("请输入要删除的艺人ID", min_value=1, step=1)
    
    if st.button("确认删除"):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            conn.begin()
            cursor.execute("SELECT stagename FROM Artist WHERE artistid = %s", (artist_id,))
            artist = cursor.fetchone()
            if not artist:
                st.error("艺人ID不存在")
            else:
                cursor.execute("DELETE FROM Contract WHERE artistid = %s", (artist_id,))
                cursor.execute("DELETE FROM ArtistWork WHERE artistid = %s", (artist_id,))
                cursor.execute("DELETE FROM ScheduleArtist WHERE artistid = %s", (artist_id,))
                cursor.execute("DELETE FROM GroupMember WHERE artistid = %s", (artist_id,))
                cursor.execute("DELETE FROM SoloArtist WHERE artistid = %s", (artist_id,))
                cursor.execute("DELETE FROM Artist WHERE artistid = %s", (artist_id,))
                conn.commit()
                st.success(f"艺人 {artist[0]} 已删除")
        except Exception as e:
            conn.rollback()
            st.error(f"删除失败: {e}")
        finally:
            cursor.close()
            conn.close()

#关联艺人到作品
elif menu == "关联艺人到作品（触发器演示）":
    st.subheader("将艺人关联到已有作品")
    st.caption("触发规则：作品发行日期不能早于艺人出道日期")
    
    conn = get_connection()
    artists = pd.read_sql("SELECT artistid, stagename, debutdate FROM Artist", conn)
    works = pd.read_sql("SELECT workid, title, releasedate FROM Work", conn)
    conn.close()
    
    col1, col2 = st.columns(2)
    with col1:
        artist_options = {f"{row['stagename']} (ID:{row['artistid']})": row['artistid'] 
                          for _, row in artists.iterrows()}
        selected_artist = st.selectbox("选择艺人", list(artist_options.keys()))
        artist_id = artist_options[selected_artist]
        debut = artists[artists['artistid'] == artist_id]['debutdate'].values[0]
        st.info(f"该艺人出道日期：{debut}")
    
    with col2:
        work_options = {f"{row['title']} (ID:{row['workid']})": row['workid'] 
                        for _, row in works.iterrows()}
        selected_work = st.selectbox("选择作品", list(work_options.keys()))
        work_id = work_options[selected_work]
        release = works[works['workid'] == work_id]['releasedate'].values[0]
        st.info(f"该作品发行日期：{release}")
    
    participation = st.selectbox("参与类型", ["main", "backup", "producer", "feature"])
    
    if st.button("关联"):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO ArtistWork (artistid, workid, participationtype)
                VALUES (%s, %s, %s)
            """, (artist_id, work_id, participation))
            conn.commit()
            st.success("关联成功！")
        except Exception as e:
            st.error(f"关联失败（触发器阻止）: {e}")
        finally:
            cursor.close()
            conn.close()

#调整合约分成
elif menu == "调整合约分成（存储过程演示）":
    st.subheader("调整艺人合约分成比例")
    st.caption("规则:调整后不能超过80%，不能为负数")
    
    conn = get_connection()
    df = pd.read_sql("""
        SELECT a.artistid, a.stagename, c.revenueshare 
        FROM Artist a
        JOIN Contract c ON a.artistid = c.artistid
        WHERE c.isactive = TRUE
    """, conn)
    conn.close()
    
    if len(df) == 0:
        st.warning("没有找到有有效合约的艺人")
    else:
        artist_options = {f"{row['stagename']} (当前 {row['revenueshare']}%)": row['artistid'] 
                          for _, row in df.iterrows()}
        selected_artist = st.selectbox("选择艺人", list(artist_options.keys()))
        artist_id = artist_options[selected_artist]
        current = df[df['artistid'] == artist_id]['revenueshare'].values[0]
        
        add_percent = st.number_input(
       "调整比例 (%)", 
       value=5.0,
       step=1.0
)
        
        if st.button("确认调整"):
            conn = get_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("CALL UpdateRevenueShare(%s, %s)", (artist_id, add_percent))
                conn.commit()
                st.success(f"分成比例已调整！{current}% → {current + add_percent}%")
                st.rerun()
            except Exception as e:
                st.error(f"调整失败: {e}")
            finally:
                cursor.close()
                conn.close()

#活跃艺人收入
elif menu == "活跃艺人收入":
    st.subheader("活跃艺人总收入")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DROP VIEW IF EXISTS ActiveArtistRevenue")
    cursor.execute("""
        CREATE VIEW ActiveArtistRevenue AS
        SELECT a.artistid, a.stagename, COALESCE(SUM(s.revenue), 0) AS total_revenue
        FROM Artist a
        LEFT JOIN ScheduleArtist sa ON a.artistid = sa.artistid
        LEFT JOIN Schedule s ON sa.scheduleid = s.scheduleid
        WHERE a.status = 'active'
        GROUP BY a.artistid, a.stagename
    """)
    conn.commit()
    cursor.close()
    
    sort_by = st.radio("排序方式", ["按收入从高到低", "按收入从低到高"])
    
    if sort_by == "按收入从高到低":
        order = "total_revenue DESC"
    else: 
        sort_by == "按收入从低到高"
        order = "total_revenue ASC"
    
    
    df = pd.read_sql(f"SELECT stagename, total_revenue FROM ActiveArtistRevenue ORDER BY {order}", conn)
    conn.close()
    
    st.dataframe(df, use_container_width=True)

