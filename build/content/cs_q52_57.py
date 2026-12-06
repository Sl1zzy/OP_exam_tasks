# -*- coding: utf-8 -*-
CONTENT = [
    {
        "n": 52,
        "title": "Программирование под Windows. Класс Control.",
        "blocks": [
            ("lead", "Control — базовый класс всех элементов управления Windows Forms. Он задаёт общий набор свойств, методов и событий, поэтому кнопки, поля ввода, панели и сама форма единообразно взаимодействуют с пользователем и родительским контейнером."),
            ("p", "Иерархия классов выглядит так: Object → MarshalByRefObject → Component → Control → ScrollableControl → ContainerControl → Form. Кнопки, поля и метки также наследуются от Control, поэтому получают его общие свойства. Control отвечает за оконный дескриптор, координаты, отрисовку и обработку ввода. Контейнеры Form, Panel и GroupBox хранят дочерние элементы в коллекции Controls; свойство Parent указывает на родителя, а Location задаёт положение относительно клиентской области родителя."),
            ("p", "Основные свойства Control: Text, Name, Tag, Location, Size, Width и Height, Visible, Enabled, BackColor, ForeColor, Font, Cursor, Anchor, Dock, TabIndex и TabStop. Свойство Anchor привязывает края элемента к краям родителя при изменении его размера, а Dock прижимает элемент к выбранной стороне или заполняет всю область Fill. Клиентская область — это часть окна без рамки и заголовка; начало координат (0, 0) находится в её левом верхнем углу, ось Y направлена вниз. Размер клиентской области задаётся свойством ClientSize."),
            ("p", "Методы Control управляют видимостью, фокусом и перерисовкой: Show и Hide показывают или скрывают элемент, Focus передаёт ему клавиатурный фокус, BringToFront и SendToBack меняют порядок наложения. Invalidate помечает область как требующую перерисовки и ставит запрос в очередь, Update вызывает перерисовку немедленно, а Refresh объединяет оба действия. Метод CreateGraphics возвращает временный объект Graphics, а PointToClient и PointToScreen переводят координаты между экраном и клиентской областью. События Click, MouseEnter, KeyDown и Paint позволяют реагировать на действия пользователя."),
            ("code", r"""public partial class MainForm : Form
{
    public MainForm()
    {
        Text = "Класс Control";
        ClientSize = new Size(420, 220);

        Button ok = new Button();
        ok.Text = "Проверить";
        ok.Location = new Point(20, 20);
        ok.Size = new Size(140, 32);
        ok.Anchor = AnchorStyles.Top | AnchorStyles.Left;
        ok.BackColor = Color.LightSteelBlue;
        ok.TabIndex = 0;
        ok.Click += Ok_Click; // подписка на событие
        Controls.Add(ok);     // кнопка становится дочерней
    }

    private void Ok_Click(object sender, EventArgs e)
    {
        Button b = (Button)sender; // sender — источник события
        b.Text = "Нажато";
        b.Enabled = false;
    }
}"""),
            ("def", ("Control", "Базовый класс элементов управления Windows Forms, задающий окно, координаты, отрисовку, ввод и набор общих свойств, методов и событий.")),
            ("def", ("Клиентская область", "Внутренняя часть окна без рамки, заголовка и системных кнопок; именно в её координатах располагаются дочерние элементы.")),
            ("def", ("Dock", "Свойство, прижимающее элемент к одной из сторон родителя или заполняющее его клиентскую область целиком.")),
            ("b", [
                "Control — корень иерархии визуальных элементов, поэтому знание его свойств экономит код.",
                "Location и Size задают прямоугольник элемента в координатах клиентской области родителя.",
                "Anchor сохраняет расстояния до краёв, Dock прижимает элемент к стороне или растягивает его.",
                "Visible и Enabled различают скрытый и недоступный элемент.",
                "Invalidate только запрашивает перерисовку, Update и Refresh выполняют её.",
                "Контейнеры хранят дочерние элементы в Controls, а Parent задаёт обратную ссылку.",
            ]),
        ],
    },
    {
        "n": 53,
        "title": "Программирование под Windows. Обработка событий.",
        "blocks": [
            ("lead", "Событие — это уведомление, которое элемент управления отправляет при действии пользователя или изменении своего состояния. В WinForms обработка событий основана на делегатах: элемент хранит список подписчиков и вызывает их в нужный момент."),
            ("p", "Сообщение от операционной системы, например WM_LBUTTONDOWN, попадает в очередь сообщений потока. Цикл сообщений, запущенный методом Application.Run, извлекает его и передаёт оконной процедуре; Control преобразует сообщение в событие MouseDown, а затем в Click. Событие — не обычный метод, а член типа делегата: снаружи к нему можно только подписаться или отписаться, а вызвать его может лишь сам класс. Поэтому попытка присвоить button.Click = ... не компилируется."),
            ("p", "Подписка выполняется оператором +=: button.Click += Button_Click. В дизайнере двойной клик по элементу создаёт обработчик и добавляет такую же строку в InitializeComponent. Стандартная сигнатура EventHandler — void (object sender, EventArgs e); обобщённый EventHandler<TEventArgs> передаёт дополнительные данные. Для мыши используется MouseEventHandler с MouseEventArgs (Button, X, Y, Clicks, Delta), для клавиатуры — KeyEventHandler с KeyEventArgs (KeyCode, KeyData, Handled, SuppressKeyPress). Параметр sender указывает на источник события, а e хранит его данные."),
            ("p", "Порядок обработки такой: сообщение ОС → очередь сообщений → цикл сообщений → оконная процедура → событие элемента → подписчики в порядке добавления. Несколько обработчиков одного события вызываются последовательно; необработанное исключение в первом прерывает цепочку. Отписка выполняется оператором -= и особенно важна для долгоживущих издателей, иначе подписчик не будет собран сборщиком мусора. События Load, Shown, FormClosing, Click, KeyDown и Paint относятся к разным этапам жизни формы."),
            ("code", r"""public partial class EventsForm : Form
{
    private int clicks = 0;
    public EventsForm()
    {
        Text = "События";
        Button btn = new Button { Text = "Нажми меня", Location = new Point(20, 20) };
        btn.Click += Btn_Click;   // первый обработчик
        btn.Click += Btn_Click2;  // второй обработчик
        Controls.Add(btn);
    }
    private void Btn_Click(object sender, EventArgs e)
    {
        clicks++;
        Text = "Нажатий: " + clicks;
    }
    private void Btn_Click2(object sender, EventArgs e)
    {
        Button b = sender as Button; // безопасное приведение
        if (b != null) b.Text = "Нажато";
    }
}"""),
            ("def", ("Событие", "Член класса, уведомляющий подписчиков о произошедшем действии или изменении состояния через делегат.")),
            ("def", ("Делегат", "Тип, описывающий сигнатуру метода; экземпляр делегата хранит ссылку на метод и позволяет вызывать его косвенно.")),
            ("def", ("sender", "Первый параметр обработчика, ссылающийся на объект, который стал источником события.")),
            ("b", [
                "Событие — член типа делегата, поэтому снаружи доступны только операции += и -=.",
                "Двойной клик в дизайнере создаёт обработчик и подписку в InitializeComponent.",
                "Сигнатура EventHandler: object sender и EventArgs e; производные классы добавляют данные.",
                "Обработчики вызываются в порядке подписки, исключение прерывает цепочку.",
                "Отписка через -= предотвращает утечки памяти у долгоживущих объектов.",
                "Цепочка обработки начинается с сообщения ОС и заканчивается вызовом подписчиков.",
            ]),
        ],
    },
    {
        "n": 54,
        "title": "Программирование под Windows. Класс Form.",
        "blocks": [
            ("lead", "Form — окно приложения и контейнер верхнего уровня, от которого наследуются собственные окна. Форма предоставляет рамку, заголовок, системные кнопки, клиентскую область и полный набор событий жизненного цикла."),
            ("p", "Ключевые свойства формы: Text задаёт заголовок, FormBorderStyle — вид рамки (None, FixedSingle, Sizable, FixedDialog), StartPosition — начальное положение (Manual, CenterScreen, WindowsDefaultLocation, CenterParent), WindowState — состояние окна. Флаги MinimizeBox и MaximizeBox убирают соответствующие кнопки, ShowInTaskbar управляет отображением на панели задач, а TopMost закрепляет окно поверх остальных. ClientSize задаёт размер клиентской области, AcceptButton и CancelButton назначают кнопки для клавиш Enter и Esc, Icon меняет значок. Form наследуется от ContainerControl, поэтому поддерживает Controls, Anchor и Dock."),
            ("p", "Жизненный цикл начинается с конструктора и создания дескриптора окна. Событие Load происходит до первого показа, Shown — после появления на экране, Activated и Deactivate связаны с получением и потерей фокуса. При закрытии сначала вызывается FormClosing, где можно отменить операцию через e.Cancel = true; затем FormClosed, после чего форма освобождается. Метод Show показывает немодальное окно, ShowDialog — модальное, Close закрывает, Hide только скрывает. Закрытие главной формы по умолчанию завершает цикл сообщений и приложение."),
            ("p", "Порядок закрытия важно учитывать при сохранении данных: FormClosing вызывается до уничтожения окна, поэтому там проверяют несохранённые изменения. Если закрытие отменено, FormClosed не наступает. Для модального окна ShowDialog возвращает DialogResult и освобождает форму после закрытия; немодальную форму закрывают методом Close, а если она не показывалась, вызывают Dispose. Владельца задают через Show(owner) или ShowDialog(owner): дочерние окна закрываются вместе с ним. Метод Application.Exit инициирует закрытие всех форм, и для каждой снова вызывается FormClosing."),
            ("code", r"""public partial class MainForm : Form
{
    public MainForm()
    {
        Text = "Класс Form";
        ClientSize = new Size(420, 240);
        StartPosition = FormStartPosition.CenterScreen;
        Button ok = new Button { Text = "OK", DialogResult = DialogResult.OK };
        Button no = new Button { Text = "Отмена", DialogResult = DialogResult.Cancel };
        ok.Location = new Point(210, 190);
        no.Location = new Point(300, 190);
        AcceptButton = ok;      // срабатывает по Enter
        CancelButton = no;      // срабатывает по Esc
        Controls.Add(ok);
        Controls.Add(no);
        FormClosing += MainForm_FormClosing;
    }
    private void MainForm_FormClosing(object sender, FormClosingEventArgs e)
    {
        DialogResult r = MessageBox.Show("Закрыть окно?", "Выход",
            MessageBoxButtons.YesNo, MessageBoxIcon.Question);
        if (r != DialogResult.Yes) e.Cancel = true; // отмена закрытия
    }
}"""),
            ("def", ("Form", "Класс окна приложения, наследующий ContainerControl и объединяющий рамку, клиентскую область, меню и события жизненного цикла.")),
            ("def", ("Модальное окно", "Окно, которое блокирует взаимодействие с родительской формой до своего закрытия, но не останавливает цикл сообщений.")),
            ("def", ("AcceptButton", "Свойство формы, указывающее кнопку, которая нажимается при получении форме клавиши Enter.")),
            ("b", [
                "Form — окно верхнего уровня и контейнер для остальных элементов управления.",
                "Load возникает до первого показа, Shown — после появления окна на экране.",
                "FormClosing можно отменить через e.Cancel, а FormClosed наступает после закрытия.",
                "Show создаёт немодальное окно, ShowDialog — модальное с возвратом DialogResult.",
                "AcceptButton и CancelButton связывают клавиши Enter и Esc с нужными кнопками.",
                "Закрытие главной формы по умолчанию завершает цикл сообщений приложения.",
            ]),
        ],
    },
    {
        "n": 55,
        "title": "Программирование под Windows. Диалоговые окна.",
        "blocks": [
            ("lead", "Диалоговое окно — временное окно для ввода данных или подтверждения действия. В WinForms стандартные диалоги берут работу на себя, а собственные диалоги строят как форму с кнопками OK и Cancel."),
            ("p", "Метод ShowDialog показывает форму модально: родительское окно блокируется, но поток и цикл сообщений продолжают работать, поэтому интерфейс не зависает. После закрытия ShowDialog возвращает значение DialogResult: OK, Cancel, Abort, Yes, No, Retry, Ignore или None. Если пользователь закрыл модальное окно крестиком, результат обычно равен Cancel, если свойство не задано иначе; свойство DialogResult формы можно задать в обработчике кнопки, и тогда окно закроется автоматически. Проверка выглядит так: if (dlg.ShowDialog() == DialogResult.OK) { ... }."),
            ("p", "Стандартные диалоги создаются как объекты соответствующих классов. OpenFileDialog и SaveFileDialog настраиваются свойствами Filter, InitialDirectory, FileName, DefaultExt, AddExtension; у OpenFileDialog есть Multiselect и CheckFileExists. FolderBrowserDialog возвращает SelectedPath, ColorDialog — Color, FontDialog — Font. Свойство Filter задаёт пары «описание|шаблон», например «Текстовые файлы (*.txt)|*.txt|Все файлы (*.*)|*.*». MessageBox.Show — статический метод: он принимает текст, заголовок, набор кнопок MessageBoxButtons и иконку MessageBoxIcon, а возвращает DialogResult."),
            ("p", "Собственный диалог — это обычная форма, у которой кнопки OK и Cancel имеют свойство DialogResult, а форма — AcceptButton и CancelButton. Вызов ShowDialog(owner) делает её модальной; после возврата OK читают введённые данные, после Cancel — ничего не меняют. Пока диалог открыт, родительское окно недоступно пользователю, поэтому данные обычно передают после возврата, а созданные ресурсы освобождают через using или Dispose. Для немодального варианта используют Show, но тогда результат нужно передавать через события или свойства."),
            ("code", r"""private void Save_Click(object sender, EventArgs e)
{
    using (SaveFileDialog dlg = new SaveFileDialog())
    {
        dlg.Filter = "Текстовые файлы (*.txt)|*.txt|Все файлы (*.*)|*.*";
        dlg.InitialDirectory = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
        dlg.FileName = "note.txt";
        if (dlg.ShowDialog() == DialogResult.OK)
        {
            // путь выбран, файл можно сохранить
            File.WriteAllText(dlg.FileName, "Привет");
        }
    }

    DialogResult r = MessageBox.Show("Продолжить?", "Вопрос",
        MessageBoxButtons.YesNo, MessageBoxIcon.Question);
    if (r == DialogResult.No) return;
}"""),
            ("def", ("Модальное окно", "Окно, блокирующее родительскую форму до закрытия; цикл сообщений при этом продолжает обрабатывать события.")),
            ("def", ("DialogResult", "Перечисление с результатом диалога; возвращается методом ShowDialog и задаётся свойством кнопки или формы.")),
            ("def", ("Filter", "Свойство файлового диалога, задающее список фильтров в формате «описание|шаблон», разделённых символом |.")),
            ("b", [
                "ShowDialog делает окно модальным и возвращает DialogResult после закрытия.",
                "Для файловых диалогов важны Filter, InitialDirectory, FileName и DefaultExt.",
                "MessageBox.Show возвращает DialogResult и не требует создания отдельной формы.",
                "Своя диалоговая форма использует кнопки с DialogResult и свойства AcceptButton и CancelButton.",
                "После OK читают введённые данные, после Cancel изменения не применяют.",
            ]),
        ],
    },
    {
        "n": 56,
        "title": "Программирование под Windows. Класс Application.",
        "blocks": [
            ("lead", "Класс Application управляет приложением WinForms: запускает цикл сообщений, завершает работу, хранит сведения о программе и обрабатывает необработанные исключения. Это служебный класс со статическими членами, экземпляр которого не создаётся."),
            ("p", "Метод Application.Run(new MainForm()) запускает цикл сообщений текущего потока и показывает главную форму; вызов блокируется, пока цикл не завершится. Application.Run() без аргумента создаёт цикл без главного окна и применяется редко. Application.Exit() завершает все циклы сообщений и закрывает открытые формы, а Application.ExitThread() — только цикл текущего потока. После возврата из Run код в Main продолжает выполняться, поэтому там обычно освобождают ресурсы."),
            ("p", "Перед созданием первого окна вызывают Application.EnableVisualStyles() и Application.SetCompatibleTextRenderingDefault(false): первый включает современные визуальные стили, второй выбирает GDI-отрисовку текста вместо GDI+. Свойства StartupPath и ExecutablePath дают папку и полный путь запущенного файла, ProductName и ProductVersion берутся из сведений о сборке. Application.DoEvents() обрабатывает накопившиеся сообщения, не запуская новый цикл, но при неумеренном использовании приводит к реентерабельности и непредсказуемому порядку действий."),
            ("p", "Необработанное исключение в обработчике события всплывает к циклу сообщений. Событие Application.ThreadException перехватывает исключения потока интерфейса, если режим установлен через Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException). Исключения фоновых потоков перехватывает AppDomain.CurrentDomain.UnhandledException. В обработчике следует показать понятное сообщение и корректно завершить приложение, поскольку после ошибки состояние программы может быть повреждено. В консольной программе Main — обычная точка входа без цикла сообщений, а в WinForms Main только настраивает приложение и передаёт управление Application.Run."),
            ("code", r"""static class Program
{
    [STAThread]
    static void Main()
    {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
        Application.ThreadException += OnThreadException;
        try
        {
            Application.Run(new MainForm()); // цикл сообщений
        }
        catch (Exception ex)
        {
            MessageBox.Show(ex.Message, "Ошибка");
        }
    }
    static void OnThreadException(object sender, ThreadExceptionEventArgs e)
    {
        MessageBox.Show(e.Exception.Message, "Ошибка");
        Application.Exit();
    }
}"""),
            ("def", ("Application", "Служебный класс со статическими членами, управляющий циклом сообщений, завершением приложения, его параметрами и обработкой исключений.")),
            ("def", ("Цикл сообщений", "Механизм, который извлекает сообщения из очереди потока и передаёт их окнам для обработки.")),
            ("def", ("DoEvents", "Метод, обрабатывающий накопленные сообщения без запуска нового цикла; требует осторожности из-за реентерабельности.")),
            ("b", [
                "Application.Run запускает цикл сообщений и блокируется до завершения цикла.",
                "Application.Exit завершает все циклы, ExitThread — только текущий поток.",
                "EnableVisualStyles и SetCompatibleTextRenderingDefault вызывают до первого окна.",
                "StartupPath, ExecutablePath, ProductName и ProductVersion дают сведения о программе.",
                "ThreadException обрабатывает ошибки UI-потока, UnhandledException — фоновых потоков.",
                "В WinForms Main настраивает приложение, а работу начинает Application.Run.",
            ]),
        ],
    },
    {
        "n": 57,
        "title": "Программирование под Windows. Введение в графику.",
        "blocks": [
            ("lead", "Графика в WinForms строится на System.Drawing: объект Graphics предоставляет методы рисования линий, фигур и текста на поверхности окна или изображения. Рисование выполняют в обработчике Paint, а результат зависит от координат, перьев, кистей и режима сглаживания."),
            ("p", "Объект Graphics — это поверхность рисования GDI+. Основные способы его получить: CreateGraphics() для временного рисования, обработчик Paint или переопределённый OnPaint с e.Graphics, а также Graphics.FromImage для рисования в Bitmap. Правильным считается рисование в Paint: при перекрытии окна или изменении размера Windows посылает WM_PAINT, и изображение восстанавливается. Координаты задаются в пикселях, начало (0, 0) находится в левом верхнем углу клиентской области, ось X направлена вправо, ось Y — вниз."),
            ("p", "Инструменты рисования: Pen задаёт цвет, толщину и стиль линии, Brush — заливку, Color — цвет, Font — шрифт, Rectangle, Point и Size — геометрию. Методы DrawLine, DrawRectangle, DrawEllipse и DrawPolygon рисуют контуры, FillRectangle и FillEllipse заливают фигуры, DrawString выводит текст, DrawImage — изображение. Перья и кисти реализуют IDisposable, поэтому их создают в using или хранят как поля. Сглаживание включают через e.Graphics.SmoothingMode = SmoothingMode.AntiAlias, а для текста настраивают TextRenderingHint."),
            ("p", "Простая анимация строится на Timer: в обработчике Tick меняют координаты объекта и вызывают Invalidate(), а фактическое рисование выполняют в OnPaint по текущим данным. Двойная буферизация (DoubleBuffered = true или SetStyle с OptimizedDoubleBuffer) уменьшает мерцание. Bitmap и Image позволяют хранить готовый рисунок, загружать его из файла и сохранять через Save с ImageFormat. Если рисовать только в Tick через CreateGraphics, картинка исчезнет при первом же перекрытии окна."),
            ("code", r"""public class BallForm : Form
{
    private int x = 20;
    private Timer timer = new Timer();
    public BallForm()
    {
        DoubleBuffered = true;       // меньше мерцания
        timer.Interval = 30;
        timer.Tick += Timer_Tick;
        timer.Start();
    }
    private void Timer_Tick(object sender, EventArgs e)
    {
        x += 5;
        if (x > ClientSize.Width - 40) x = 0;
        Invalidate();                // запрос перерисовки
    }
    protected override void OnPaint(PaintEventArgs e)
    {
        base.OnPaint(e);
        e.Graphics.SmoothingMode = SmoothingMode.AntiAlias;
        using (Brush b = new SolidBrush(Color.Orange))
            e.Graphics.FillEllipse(b, x, 40, 40, 40);
    }
}"""),
            ("def", ("Graphics", "Объект GDI+, предоставляющий методы рисования на окне, изображении или другом устройстве вывода.")),
            ("def", ("Pen и Brush", "Pen описывает контур линии или фигуры, а Brush — сплошную или градиентную заливку внутренней области.")),
            ("def", ("Двойная буферизация", "Приём, при котором кадр сначала рисуется в скрытом буфере, а затем целиком выводится на экран, уменьшая мерцание.")),
            ("b", [
                "Graphics получают в Paint или OnPaint, а не только через CreateGraphics.",
                "Pen рисует контур, Brush выполняет заливку, Color и Font задают оформление.",
                "Invalidate запрашивает перерисовку, а сам Paint выполняется позже.",
                "SmoothingMode улучшает качество линий, DoubleBuffered уменьшает мерцание.",
                "Связка Timer, Invalidate и OnPaint позволяет сделать простую анимацию.",
            ]),
        ],
    },
]
