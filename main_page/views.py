from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from dotenv import dotenv_values, set_key
from django.shortcuts import redirect
from django .shortcuts import render 
from dotenv import load_dotenv
import pyodbc
import os



load_dotenv()
def  pyodbc_connect():
    DRIVER_NAME =os.getenv("DRIVER_NAME")
    SERVER_NAME = os.getenv("SERVER_NAME")
    DATABASE_NAME = os.getenv("DATABASE_NAME")
    PORT=os.getenv('PORT')
    if PORT and PORT.strip():
        SERVER_NAME=f"{SERVER_NAME},{PORT.strip()}"
    else:
        SERVER_NAME=SERVER_NAME
        

    connection_string = f"""
        DRIVER={{{DRIVER_NAME}}};
        SERVER={SERVER_NAME};
        DATABASE={DATABASE_NAME};
        Trusted_Connection=yes;
        """
    return pyodbc.connect(connection_string)

def user_test(user):
   
    return user.is_staff
    


    
def user_type():
    conn= pyodbc_connect()
    cursor=conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM informations WHERE user_type ='2'")
    count_user = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM informations")
    all = cursor.fetchone()[0]

    cursor.close()
    conn.close()
    return (count_user,all)

def admin_options():
    
    conn=pyodbc_connect()
    cursor=conn.cursor()
    admin=cursor.execute("  SELECT distinct user_name FROM informations WHERE user_type = '*' ")
    result= (admin.fetchall())
    
    conn.close()
    return(result)



@login_required(login_url='accounts/login/')
def main_views(request):
    conn = pyodbc_connect()
    cursor = conn.cursor()

  
    search_query = request.GET.get('q', '').strip()


    if search_query:
        cursor.execute("""
            SELECT 
                 [id]
                ,[first_name]
                ,[last_name]
                ,SUBSTRING([user_name], CHARINDEX('\', [user_name]) + 1, LEN([user_name])) AS [user_name]
                ,[user_type]
                ,[visitor_id]
            FROM informations 
            WHERE first_name LIKE ? OR last_name LIKE ? OR visitor_id LIKE ? OR user_name LIKE ?
        """, (f"%{search_query}%",f"%{search_query}%",f"%{search_query}%",f"%{search_query}%",))
    else:
        cursor.execute("SELECT * FROM informations ORDER BY creaeted_at DESC")

    columns = [column[0] for column in cursor.description]
    rows = cursor.fetchall()
  
    data = []
    for row in rows:
        row_dict = dict(zip(columns, row))
        username = row_dict.get('user_name', '')
        if '/' in username:
            username = username.split('/')[-1]  
        row_dict['cleaned_user_name'] = username
        data.append(row_dict)

    carts = user_type()    

    cursor.close()
    conn.close()
    user=get_user_model()
    count=user.objects.filter(is_staff=True).count()

   
    return render(
        request,
        'main page/main_page.html',
        {
            'data': data,
            'user_carts': carts[0],
            'all_carts': carts[1],
            'staff_users':count,
            'search_query': search_query,
        }
    )
    
user_passes_test(user_test)
@login_required(login_url='/accounts/login/')
def create_user(request):
    fields = ["first_name", "last_name", "user_name", "user_type", "visitor_id"]
    conn = pyodbc_connect()
    cursor = conn.cursor()
    admin_list = []  # برای نگهداری مدیران (یا سرپرست‌ها)
    
    if request.method == 'POST':
        data = {field: request.POST.get(field, "").strip() for field in fields}
        admin_selected=request.POST.get('admin_select',"").strip()
        print(admin_selected)

        # بررسی پر بودن فیلدها
        if not all(data.values()):
            return render(request, 'main page/create_view.html', {
                "form": data,
                "error": "لطفاً همه فیلدها را پر کنید.",
               
            })
        
     
      
        cursor.execute("SELECT first_name, last_name,user_name,user_type FROM informations WHERE user_name = ?", (admin_selected,))
        admin_select=cursor.fetchall()
       
      

        cursor.execute("""
            INSERT INTO informations (first_name, last_name, user_name, user_type, visitor_id, creaeted_at)
            VALUES (?, ?, ?, ?, ?, SYSDATETIME())
        """, (
            data["first_name"],
            data["last_name"],
            f"DOMAIN/{data['user_name']}",
            data["user_type"],
            data["visitor_id"],
            
        ))

        if  str(data["user_type"])== "3":
            cursor.execute("""
                INSERT INTO informations (first_name, last_name, user_name, user_type, visitor_id, creaeted_at)
                VALUES (?, ?, ?, ?, ?, SYSDATETIME())
            """, (
                admin_select[0][0],
               admin_select[0][1],
                admin_select[0][2],
                admin_select[0][3],
                data["visitor_id"],
                
        ))
           

     

        conn.commit()

        return redirect("main_page")

    else:
       
        cursor.execute("SELECT  distinct user_name FROM informations WHERE user_type = '*'")
        admin_list = cursor.fetchall()
        cursor.close()
        conn.close()

    return render(request, 'main page/create_view.html', {
        "form": {field: "" for field in fields},
        "admin_list": admin_list,
        "user_type": '',

    })
# @user_passes_test(user_test,login_url=False)
@login_required(login_url='accounts/login/')
def update_user(request,pk):
    fields=["first_name","last_name","user_name","user_type","visitor_id"]
    conn=pyodbc_connect()
    cursor= conn.cursor()
    admin_list=admin_options()

    if request.method == 'GET':
       
        cursor.execute(f'SELECT * FROM informations where ID = {pk}')
        
        columns = [column[0] for column in cursor.description]
        rows = cursor.fetchall()

        data = []
        for row in rows:
            row_dict = dict(zip(columns, row))
            username = row_dict.get('user_name', '')
            if '/' in username:
                username = username.split('/')[-1]  
            row_dict['user_name'] = username
            data.append(row_dict)
       

        
        return render(request,'main page/edit_user.html', {"form": data[0], "user_id":pk,"admin_list": admin_list,} )

    
    if request.method =='POST':
        
        data={field:request.POST.get(field,"").strip() for field in fields}
        admin_selected=request.POST.get('admin_select',0).strip()
        
        if not all(data.values()):
            return render(request, 'main page/edit_user.html', {
                            "form": data ,
                            "error": "لطفاً همه فیلدها را پر کنید.",
                            
                            "user_id":pk})


        cursor.execute("UPDATE informations SET [first_name]=?,[last_name]=?, [user_name]=? ,[user_type]=? ,[visitor_id]=? ,[modified_at]=SYSDATETIME() WHERE [id] =? ",
                        (data["first_name"],data["last_name"],data["user_name"],data["user_type"],data["visitor_id"],pk))
        


        if str(data["user_type"])=="3":

            cursor.execute("SELECT first_name , last_name ,user_name, user_type FROM informations WHERE user_name =? ",(admin_selected,))
            admin_select = cursor.fetchone()

            if admin_select :
                cursor.execute( "SELECT COUNT(*) FROM informations WHERE visitor_id = ? AND user_type = '*'",(data["visitor_id"],))
                exists=cursor.fetchone()[0]

            if exists:
                    
                    cursor.execute("""
                        UPDATE informations
                        SET first_name = ?, last_name = ?, user_name = ?, user_type = ?, modified_at = SYSDATETIME()
                        WHERE visitor_id = ? AND user_type = '*'
                    """, (
                        admin_select[0],
                        admin_select[1],
                        admin_select[2],
                        admin_select[3],
                        data["visitor_id"]
                    ))


        conn.commit()

        cursor.close()
        conn.close()
        
        return redirect("main_page")  

    else:
    
        cursor.execute("SELECT * FROM informations WHERE ID=?", (pk,))
        row = cursor.fetchone()
        cursor.close()
        conn.close()

        if not row:
            return render(request, 'main page/edit_user.html', {
                "error": "کاربر پیدا نشد."
            })

        columns = ["ID"] + fields  
        form_data = dict(zip(columns, row))

        return render(request, 'main page/edit_user.html', {
            "form": form_data 
            ,"user_id":pk,
            "admin_list": admin_list,
            })
    
@user_passes_test(user_test)
@login_required(login_url='/accounts/login/')
def delete_user(request,pk):
    if request.method =='POST':
        conn=pyodbc_connect()
        cursor=conn.cursor()
        cursor.execute('DELETE FROM informations WHERE [id]=?;',(pk,))
        conn.commit()
        cursor.close()
        conn.close()
        
        return redirect("main_page")
    
    
    return render(request,'main page/delete_view.html',{'user_ID':pk})

#SETTING PAGES
def setting(request): 
    driver_name=os.getenv("DRIVER_NAME") 
    server_name=os.getenv("SERVER_NAME") 
    name=os.getenv("DATABASE_NAME") 
    port=os.getenv("PORT") 
    
    return render(request,'main page/setting.html',{'name':name,'server_name':server_name ,'driver_name':driver_name,'port':port})

ENV_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
@user_passes_test(user_test)
def setting_edit(request):
  
    if request.method == 'POST':
        driver_name = request.POST.get('driver_name')
        server_name = request.POST.get('server_name')
        db_name = request.POST.get('name')
        port=request.POST.get('port')

        
        set_key(ENV_PATH, 'DRIVER_NAME', driver_name)
        set_key(ENV_PATH, 'SERVER_NAME', server_name)
        set_key(ENV_PATH, 'DATABASE_NAME', db_name)
        set_key(ENV_PATH, 'PORT', port)

        return redirect('main_page')  

    env = dotenv_values(ENV_PATH)
    driver_name = env.get('DRIVER_NAME', '')
    server_name = env.get('SERVER_NAME', '')
    name = env.get('DATABASE_NAME','')
    port=name = env.get('PORT', '')

    return render(request, 'main page/edit_setting.html', {
        'driver_name': driver_name,
        'server_name': server_name,
        'name': name,
        'port': port
    })